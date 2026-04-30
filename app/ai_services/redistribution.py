"""Sample redistribution recommendations module."""

from typing import List, Dict
from sqlalchemy.orm import Session

from app.models.sample import Sample, SampleStatus


def get_redistribution_recommendations(db: Session) -> List[Dict]:
    """Get recommendations for sample redistribution between storage locations."""
    
    location_stats = db.execute(
        """
        SELECT 
            storage_location,
            COUNT(*) as total_samples,
            SUM(current_quantity) as total_quantity,
            AVG(current_quantity) as avg_quantity
        FROM samples 
        WHERE status != 'DEPLETED' AND status != 'DISPOSED'
        GROUP BY storage_location
        """
    ).fetchall()
    
    if not location_stats:
        return []
    
    total_quantity = sum(row[2] or 0 for row in location_stats)
    num_locations = len(location_stats)
    avg_per_location = total_quantity / num_locations if num_locations > 0 else 0
    
    recommendations = []
    
    surplus_locations = [(row[0], row[2], row[2] - avg_per_location) 
                         for row in location_stats if (row[2] or 0) > avg_per_location * 1.2]
    deficit_locations = [(row[0], row[2], avg_per_location - row[2]) 
                         for row in location_stats if (row[2] or 0) < avg_per_location * 0.8]
    
    for surplus_loc, surplus_qty, surplus_amount in surplus_locations:
        for deficit_loc, deficit_qty, deficit_amount in deficit_locations:
            transfer_amount = min(surplus_amount * 0.5, deficit_amount * 0.8)
            
            if transfer_amount > 50:
                recommendations.append({
                    "source_location_id": surplus_loc,
                    "source_location_name": surplus_loc,
                    "destination_location_id": deficit_loc,
                    "destination_location_name": deficit_loc,
                    "recommended_quantity": int(transfer_amount),
                    "source_available_quantity": int(surplus_qty),
                    "destination_deficit": int(deficit_amount),
                    "priority": "high" if deficit_amount > avg_per_location * 0.5 else "normal",
                    "justification": f"Перераспределение для балансировки: {surplus_loc} имеет избыток ({surplus_qty} шт), {deficit_loc} имеет дефицит ({deficit_qty} шт)"
                })
    
    recommendations.sort(key=lambda x: (x["priority"] == "high", x["destination_deficit"]), reverse=True)
    
    return recommendations[:10]
