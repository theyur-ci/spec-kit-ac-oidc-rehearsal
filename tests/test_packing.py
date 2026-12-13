import pytest

from labels import labels
from packing import boxes, pack


def test_boxes():
    assert boxes(0, 2) == 0
    assert boxes(1, 2) == 1
    assert boxes(6, 3) == 2
    assert boxes(7, 3) == 3


@pytest.mark.parametrize("function,args", [
    (boxes, (-1, 2)), (boxes, (1, 0)), (pack, ([], 0)), (pack, ([4], 3)),
    (pack, ([0], 3)),
])
def test_invalid(function, args):
    with pytest.raises(ValueError):
        function(*args)


@pytest.mark.parametrize("limit", [-1, 0])
def test_nonpositive_limit(limit):
    with pytest.raises(ValueError, match="weight limit must be positive"):
        pack([1], limit)


def test_pack():
    assert pack([], 10) == []
    assert pack([2, 3, 4, 1, 5], 5) == [[2, 3], [4, 1], [5]]


def test_negative_label_count():
    with pytest.raises(ValueError, match="label count must be nonnegative"):
        labels(-1)


def test_labels():
    assert labels(0) == []
    assert labels(10)[0] == "Box 01 of 10"
    assert labels(10)[-1] == "Box 10 of 10"
