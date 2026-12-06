"""Reproducible, experimental postprocessing study; does not modify model/UI."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import time

import cv2
import numpy as np
import onnxruntime as ort
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kernelft.infrastructure.neural_edge import build_rgb_guidance


def positions(n, tile, overlap=64):
    return sorted(set(list(range(0, max(n-tile, 0)+1, tile-overlap)) + [max(n-tile, 0)]))


def infer(session, features, tile):
    h, w = features.shape[-2:]
    ph, pw = (-h) % 8, (-w) % 8
    if tile:
        ph, pw = max(ph, tile-h), max(pw, tile-w)
    x = np.pad(features, ((0,0),(0,0),(0,ph),(0,pw)), mode='reflect')
    if not tile:
        return session.run(None, {'input_rgb_guidance': x})[0][0,0,:h,:w]
    acc = np.zeros(x.shape[-2:], np.float32)
    weights = np.zeros_like(acc)
    window = np.maximum(np.outer(np.hanning(tile), np.hanning(tile)), .001).astype(np.float32)
    for y in positions(x.shape[-2], tile):
        for z in positions(x.shape[-1], tile):
            p = session.run(None, {'input_rgb_guidance': np.ascontiguousarray(x[:,:,y:y+tile,z:z+tile])})[0][0,0]
            acc[y:y+tile,z:z+tile] += p*window
            weights[y:y+tile,z:z+tile] += window
    return (acc/weights)[:h,:w]


def thin_response(image, probability):
    # Colour-vector structure tensor provides orientation even at chromatic edges.
    x = cv2.GaussianBlur(image.astype(np.float32)/255, (0,0), .8)
    dx = cv2.Sobel(x, cv2.CV_32F,1,0)
    dy = cv2.Sobel(x, cv2.CV_32F,0,1)
    theta = .5*np.arctan2(2*(dx*dy).sum(2), (dx*dx-dy*dy).sum(2))
    yy, xx = np.indices(probability.shape, dtype=np.float32)
    ux, uy = np.cos(theta), np.sin(theta)
    a = cv2.remap(probability,xx+ux,yy+uy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    b = cv2.remap(probability,xx-ux,yy-uy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    return np.where((probability>=a)&(probability>b),probability,0)


def mask_from(nms, high, low_ratio=.5, min_length=8):
    weak = (nms >= high*low_ratio).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(weak,8)
    strong_ids = np.unique(labels[nms>=high])
    keep = np.zeros(count,bool)
    keep[strong_ids] = True
    keep &= stats[:,cv2.CC_STAT_AREA]>=min_length
    keep[0] = False
    return keep[labels]


def score(mask, target, tolerance=2):
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*tolerance+1,)*2)
    a = cv2.dilate(target.astype(np.uint8),kernel)>0
    b = cv2.dilate(mask.astype(np.uint8),kernel)>0
    p = float((mask&a).sum()/max(mask.sum(),1))
    r = float((target&b).sum()/max(target.sum(),1))
    return {'precision':p,'recall':r,'f1':2*p*r/max(p+r,1e-12)}


def fixture(seed):
    rng = np.random.default_rng(seed)
    labels = np.zeros((256,256),np.uint8)
    for i in range(1,9):
        center = tuple(int(v) for v in rng.integers(20,236,2))
        cv2.circle(labels,center,int(rng.integers(8,65)),i,-1)
    colors = rng.integers(20,235,(9,3),dtype=np.uint8)
    image = colors[labels]
    # Reference comes from the FINAL visible raster, so no occluded boundaries.
    target = np.zeros_like(labels,bool)
    target[:,1:] |= labels[:,1:]!=labels[:,:-1]
    target[1:,:] |= labels[1:,:]!=labels[:-1,:]
    return image, target


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--model',type=Path,required=True)
    parser.add_argument('--image',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    out=args.output; out.mkdir(parents=True,exist_ok=True)
    options=ort.SessionOptions(); options.intra_op_num_threads=4
    session=ort.InferenceSession(str(args.model),sess_options=options,providers=['CPUExecutionProvider'])
    image=cv2.imread(str(args.image)); assert image is not None
    features,base=build_rgb_guidance(image)
    support=cv2.dilate((base>=.03).astype(np.uint8),np.ones((3,3),np.uint8))>0
    results={}; probs={}
    for tile in (0,256,512):
        start=time.time(); p=infer(session,features,tile); probs[tile]=p
        np.save(out/f'probability_{tile or "full"}.npy',p)
        results[str(tile or 'full')]={'seconds':time.time()-start,'raw_coverage':float((p>=.5).mean()),'supported_coverage':float(((p>=.5)&support).mean()),'fused_coverage':float(((1-(1-p)*(1-.5*base)>=.5)&support).mean())}
        print('inference',tile,results[str(tile or 'full')],flush=True)
    for tile in (256,512):
        results[str(tile)]['mae_vs_full']=float(np.abs(probs[tile]-probs[0]).mean())
    # Modest diagnostic calibration only; not natural-image validation.
    candidates=(.4,.5,.6,.7,.8,.9)
    calibration={str(t):[] for t in candidates}
    for seed in range(100,108):
        im,gt=fixture(seed); f,_=build_rgb_guidance(im); p=infer(session,f,256); nms=thin_response(im,p)
        for t in candidates: calibration[str(t)].append(score(mask_from(nms,t),gt)['f1'])
    high=max(candidates,key=lambda t:np.mean(calibration[str(t)]))
    holdout=[]
    for seed in range(200,208):
        im,gt=fixture(seed); f,b=build_rgb_guidance(im); p=infer(session,f,256)
        holdout.append({'seed':seed,'original':score(p>=.5,gt),'refined':score(mask_from(thin_response(im,p),high),gt)})
    p=probs[512]; nms=thin_response(image,p)*support
    mask=mask_from(nms,high)
    original=(1-(1-probs[0])*(1-.5*base)>=.5)&support
    panels=[]
    def save(name,mask):
        colored=np.zeros_like(image); colored[mask]=image[mask]
        assert np.array_equal(colored[mask],image[mask])
        assert not colored[~mask].any()
        cv2.imwrite(str(out/f'{name}.png'),colored)
        cv2.imwrite(str(out/f'{name}_mask.png'),mask.astype(np.uint8)*255)
        return cv2.cvtColor(colored,cv2.COLOR_BGR2RGB)
    panels.append(('Original',cv2.cvtColor(image,cv2.COLOR_BGR2RGB)))
    panels.append(('Anterior: full + fusion',save('before',original)))
    panels.append(('512: modelo sin fusion',save('raw_512',(p>=.5)&support)))
    for width in (1,3,5):
        m=cv2.dilate(mask.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(width,width)))>0
        panels.append((f'Refinado: grosor nominal {width}px',save(f'refined_width_{width}',m)))
    canvas=Image.new('RGB',(1440,3*510),'#171c24'); draw=ImageDraw.Draw(canvas)
    for i,(label,arr) in enumerate(panels):
        im=Image.fromarray(arr); im.thumbnail((710,474)); x=(i%2)*720; y=(i//2)*510
        canvas.paste(im,(x,y+30)); draw.text((x+10,y+8),label,fill='white')
    canvas.save(out/'comparison.jpg',quality=95)
    # Repeatable perturbations on a fixed real crop; align shift before scoring.
    crop=image[300:812,650:1162]; f,b=build_rgb_guidance(crop); reference=infer(session,f,512)
    refmask=mask_from(thin_response(crop,reference),high)
    rng=np.random.default_rng(909)
    variants={'exposure':np.clip(crop.astype(float)*1.03,0,255).astype(np.uint8),'noise_sigma_1':np.clip(crop.astype(float)+rng.normal(0,1,crop.shape),0,255).astype(np.uint8),'shift_2px':cv2.warpAffine(crop,np.float32([[1,0,2],[0,1,0]]),(512,512),borderMode=cv2.BORDER_REFLECT_101)}
    stability={}
    for key,im in variants.items():
        f,_=build_rgb_guidance(im); q=infer(session,f,512); m=mask_from(thin_response(im,q),high)
        if key=='shift_2px': q=q[:,2:]; m=m[:,2:]; rp=reference[:,:-2]; rm=refmask[:,:-2]
        else: rp=reference; rm=refmask
        stability[key]={'probability_mae':float(np.abs(q-rp).mean()),'mask_iou':float((m&rm).sum()/max((m|rm).sum(),1)),'boundary_agreement':score(m,rm)}
    report={'model_sha256':hashlib.sha256(args.model.read_bytes()).hexdigest(),'training_rerun':False,'inference':results,'experimental_config':{'tile':512,'overlap':64,'high':high,'low_ratio':.5,'min_length':8,'detail_fusion':0,'nominal_widths':[1,3,5]},'calibration_kind':'8 synthetic visible-raster circles; not natural-image calibration','calibration':{k:float(np.mean(v)) for k,v in calibration.items()},'synthetic_holdout':holdout,'real_image':{'before_coverage':float(original.mean()),'refined_coverage':float(mask.mean()),'rgb_copy_exact':True,'support_violations_width1':int((mask&~support).sum()),'ground_truth_available':False},'stability':stability,'limitations':['No evidence yet of natural-image precision improvement.','Width is nominal structuring element size; junctions can be wider.','Synthetic calibration is diagnostic, not release approval.']}
    (out/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(json.dumps(report,indent=2),flush=True)


if __name__=='__main__': main()
