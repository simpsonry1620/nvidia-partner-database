#!/usr/bin/env python3
"""
Script to seed the competencies table with NVIDIA competencies.
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.models.competency import Competency


def seed_competencies():
    """Seed the competencies table with NVIDIA competencies."""
    db = SessionLocal()
    
    competencies = [
        {
            "name": "Visualization",
            "description": "Graphics and visualization technologies"
        },
        {
            "name": "Compute",
            "description": "General computing and processing capabilities"
        },
        {
            "name": "NVIDIA Technologies",
            "description": "Core NVIDIA technology stack"
        },
        {
            "name": "Embedded Compute",
            "description": "Embedded computing solutions"
        },
        {
            "name": "Networking",
            "description": "Network infrastructure and connectivity"
        },
        {
            "name": "DGX AI Compute Systems",
            "description": "DGX AI computing platforms and systems"
        },
        {
            "name": "NVIDIA AI",
            "description": "Artificial intelligence and machine learning"
        },
        {
            "name": "DGX Cloud",
            "description": "Cloud-based AI computing solutions"
        },
        {
            "name": "NVIDIA Omniverse",
            "description": "3D design collaboration and simulation platform"
        },
        {
            "name": "NVIDIA Virtual Desktops",
            "description": "Virtual desktop infrastructure solutions"
        }
    ]
    
    try:
        for comp_data in competencies:
            # Check if competency already exists
            existing = db.query(Competency).filter(Competency.name == comp_data["name"]).first()
            if not existing:
                competency = Competency(**comp_data)
                db.add(competency)
                print(f"Added competency: {comp_data['name']}")
            else:
                print(f"Competency already exists: {comp_data['name']}")
        
        db.commit()
        print("✅ Competencies seeded successfully!")
        
    except Exception as e:
        print(f"❌ Error seeding competencies: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    seed_competencies()
