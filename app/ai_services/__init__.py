"""AI Services for Samplika"""

from .redistribution import get_redistribution_recommendations
from .shelf_life import analyze_shelf_life_discrepancies
from .protocol_generator import generate_withdrawal_protocol
from .depletion_risk import analyze_depletion_risk

__all__ = [
    'get_redistribution_recommendations',
    'analyze_shelf_life_discrepancies',
    'generate_withdrawal_protocol',
    'analyze_depletion_risk'
]
