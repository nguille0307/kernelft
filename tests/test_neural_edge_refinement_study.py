import numpy as np

from tools.neural_edge_refinement_study import fixture, mask_from, positions, thin_response


def test_hysteresis_keeps_connected_weak_edge_and_rejects_island():
    response = np.zeros((20,20),np.float32)
    response[10,2:15]=.4
    response[10,5]=.9
    response[2,2:5]=.4
    mask=mask_from(response,.8,min_length=4)
    assert mask[10,2:15].all()
    assert mask.sum()==13


def test_flat_response_cannot_become_full_mask():
    image=np.full((32,32,3),127,np.uint8)
    nms=thin_response(image,np.full((32,32),.9,np.float32))
    assert not mask_from(nms,.5).any()


def test_tiles_cover_entire_odd_sized_axis():
    covered=np.zeros(1288,bool)
    for start in positions(1288,512): covered[start:start+512]=True
    assert covered.all()


def test_procedural_target_tracks_visible_color_transitions():
    image,target=fixture(100)
    transitions=np.zeros(target.shape,bool)
    transitions[:,1:] |= np.any(image[:,1:]!=image[:,:-1],axis=2)
    transitions[1:,:] |= np.any(image[1:,:]!=image[:-1,:],axis=2)
    assert np.array_equal(target,transitions)
