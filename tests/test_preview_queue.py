from kernelft.application.preview_queue import LatestRequestSlot


def test_latest_request_slot_keeps_one_active_and_only_the_latest_pending():
    slot = LatestRequestSlot[int]()
    assert slot.offer(0)
    for value in range(1, 100):
        assert not slot.offer(value)
        assert slot.active
        assert slot.pending == value
    assert slot.complete() == 99
    assert slot.active
    assert slot.pending is None
    assert slot.complete() is None
    assert not slot.active


def test_latest_request_slot_can_cancel_stale_pending_work():
    slot = LatestRequestSlot[str]()
    assert slot.offer("active")
    assert not slot.offer("stale")
    slot.cancel_pending()
    assert slot.complete() is None
    assert not slot.active
