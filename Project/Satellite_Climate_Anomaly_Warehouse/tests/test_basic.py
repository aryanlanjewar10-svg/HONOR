from src.ingestion import CoordinateProjectionError
from src.spatial_analysis import heatwave_spells_numba

def test_custom_exception():
    assert issubclass(CoordinateProjectionError,ValueError)

def test_spell_lengths():
    assert list(heatwave_spells_numba([31,33,34,29,35],32))==[2,1]
