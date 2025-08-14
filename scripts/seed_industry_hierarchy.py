#!/usr/bin/env python3
"""
Industry Hierarchy Seeding Script

This script populates the industry_hierarchies table with:
1. Level 0: 20 top-level industries
2. US Public Sector: Complete hierarchical breakdown

Usage:
    python scripts/seed_industry_hierarchy.py

Requirements:
    - Database connection via Docker
    - IndustryHierarchy model must exist
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.db.database import SessionLocal
from app.models.industry_hierarchy import IndustryHierarchy
from sqlalchemy import and_


def create_level_0_industries(db: Session):
    """Create the 20 Level 0 top-level industries."""
    level_0_industries = [
        "Architecture, Engineering, Construction, and Operations",
        "Automotive",
        "Consumer Internet",
        "Distribution",
        "Energy",
        "Financial Services",
        "Gaming",
        "General Independent Software Vendor",
        "Global Public Sector",
        "Healthcare and Life Sciences",
        "Industrial and Manufacturing",
        "Media and Entertainment",
        "OEM",
        "US Public Sector",
        "Restaurants and Quick Service",
        "Retail and Consumer Packaged Goods",
        "Robotics",
        "Smart Cities and Spaces",
        "Supercomputing",
        "Telecommunications"
    ]
    
    print("Creating Level 0 industries...")
    for i, name in enumerate(level_0_industries):
        # Check if already exists
        existing = db.query(IndustryHierarchy).filter(
            IndustryHierarchy.name == name
        ).first()
        
        if existing:
            print(f"  ✓ {name} (already exists)")
            continue
        
        hierarchy = IndustryHierarchy(
            name=name,
            code=name.upper().replace(" ", "_").replace(",", "").replace("-", "_"),
            description=f"Top-level industry category: {name}",
            level=0,
            level_name="Level 0",
            parent_id=None,
            sort_order=i + 1,
            is_leaf=False,
            is_active=True
        )
        
        db.add(hierarchy)
        print(f"  + {name}")
    
    db.commit()
    print(f"Created {len(level_0_industries)} Level 0 industries\n")


def create_us_public_sector_hierarchy(db: Session):
    """Create the complete US Public Sector hierarchy."""
    print("Creating US Public Sector hierarchy...")
    
    # Get US Public Sector root
    us_public_sector = db.query(IndustryHierarchy).filter(
        IndustryHierarchy.name == "US Public Sector"
    ).first()
    
    if not us_public_sector:
        print("  ✗ US Public Sector root not found. Run Level 0 creation first.")
        return
    
    # Level 1: US Federal, State Local and Education
    level_1_data = [
        ("US Federal", "US_FED", "Federal government agencies and departments", 1),
        ("State Local and Education", "SLED", "State, local government and education institutions", 2)
    ]
    
    level_1_nodes = {}
    for name, code, description, sort_order in level_1_data:
        existing = db.query(IndustryHierarchy).filter(
            and_(IndustryHierarchy.name == name, IndustryHierarchy.parent_id == us_public_sector.id)
        ).first()
        
        if existing:
            level_1_nodes[name] = existing
            print(f"  ✓ {name} (already exists)")
            continue
        
        hierarchy = IndustryHierarchy(
            name=name,
            code=code,
            description=description,
            level=1,
            level_name="Level 1",
            parent_id=us_public_sector.id,
            sort_order=sort_order,
            is_leaf=False,
            is_active=True
        )
        
        db.add(hierarchy)
        db.flush()  # Get the ID
        level_1_nodes[name] = hierarchy
        print(f"  + {name}")
    
    db.commit()
    
    # Level 2: Civilian, Department of Defense, Intelligence Community, etc.
    level_2_data = [
        # Under US Federal
        ("Civilian", "CIVILIAN", "Civilian federal agencies", 1, "US Federal"),
        ("Department of Defense", "DOD", "Department of Defense agencies", 2, "US Federal"),
        ("Intelligence Community", "INTEL", "Intelligence community agencies", 3, "US Federal"),
        ("US Federal Vendor", "US_FED_VENDOR", "Vendors serving federal agencies", 4, "US Federal"),
        
        # Under State Local and Education
        ("State Level Government", "STATE", "State government agencies", 1, "State Local and Education"),
        ("Local Government", "LOCAL", "Local government agencies", 2, "State Local and Education"),
        ("Education", "EDUCATION", "Educational institutions", 3, "State Local and Education")
    ]
    
    level_2_nodes = {}
    for name, code, description, sort_order, parent_name in level_2_data:
        parent = level_1_nodes.get(parent_name)
        if not parent:
            print(f"  ✗ Parent {parent_name} not found for {name}")
            continue
        
        existing = db.query(IndustryHierarchy).filter(
            and_(IndustryHierarchy.name == name, IndustryHierarchy.parent_id == parent.id)
        ).first()
        
        if existing:
            level_2_nodes[name] = existing
            print(f"  ✓ {name} (already exists)")
            continue
        
        hierarchy = IndustryHierarchy(
            name=name,
            code=code,
            description=description,
            level=2,
            level_name="Level 2",
            parent_id=parent.id,
            sort_order=sort_order,
            is_leaf=False,
            is_active=True
        )
        
        db.add(hierarchy)
        db.flush()
        level_2_nodes[name] = hierarchy
        print(f"  + {name}")
    
    db.commit()
    
    # Level 3: Executive Branch, Legislative Branch, Judicial Branch, etc.
    level_3_data = [
        # Under Civilian
        ("Executive Branch", "EXEC", "Executive branch departments", 1, "Civilian"),
        ("Legislative Branch", "LEGIS", "Legislative branch agencies", 2, "Civilian"),
        ("Judicial Branch", "JUDICIAL", "Judicial branch agencies", 3, "Civilian"),
        ("Civilian-Specific Vendor", "CIV_VENDOR", "Vendors serving civilian agencies", 4, "Civilian"),
        
        # Under Department of Defense
        ("US Air Force", "USAF", "United States Air Force", 1, "Department of Defense"),
        ("US Army", "USA", "United States Army", 2, "Department of Defense"),
        ("US Navy", "USN", "United States Navy", 3, "Department of Defense"),
        ("US Marine Corps", "USMC", "United States Marine Corps", 4, "Department of Defense"),
        ("Department of Defense Specific Vendor", "DOD_VENDOR", "Vendors serving DoD", 5, "Department of Defense")
    ]
    
    level_3_nodes = {}
    for name, code, description, sort_order, parent_name in level_3_data:
        parent = level_2_nodes.get(parent_name)
        if not parent:
            print(f"  ✗ Parent {parent_name} not found for {name}")
            continue
        
        existing = db.query(IndustryHierarchy).filter(
            and_(IndustryHierarchy.name == name, IndustryHierarchy.parent_id == parent.id)
        ).first()
        
        if existing:
            level_3_nodes[name] = existing
            print(f"  ✓ {name} (already exists)")
            continue
        
        hierarchy = IndustryHierarchy(
            name=name,
            code=code,
            description=description,
            level=3,
            level_name="Level 3",
            parent_id=parent.id,
            sort_order=sort_order,
            is_leaf=False,
            is_active=True
        )
        
        db.add(hierarchy)
        db.flush()
        level_3_nodes[name] = existing
        print(f"  + {name}")
    
    db.commit()
    
    # Level 4: Executive Branch Departments
    level_4_data = [
        ("Department of Agriculture", "USDA", "Department of Agriculture", 1, "Executive Branch"),
        ("Department of Commerce", "DOC", "Department of Commerce", 2, "Executive Branch"),
        ("Department of Education", "ED", "Department of Education", 3, "Executive Branch"),
        ("Department of Energy", "DOE", "Department of Energy", 4, "Executive Branch"),
        ("Department of Health and Human Services", "HHS", "Department of Health and Human Services", 5, "Executive Branch"),
        ("Department of Homeland Security", "DHS", "Department of Homeland Security", 6, "Executive Branch"),
        ("Department of Housing and Urban Development", "HUD", "Department of Housing and Urban Development", 7, "Executive Branch"),
        ("Department of the Interior", "DOI", "Department of the Interior", 8, "Executive Branch"),
        ("Department of Justice", "DOJ", "Department of Justice", 9, "Executive Branch"),
        ("Department of Labor", "DOL", "Department of Labor", 10, "Executive Branch"),
        ("Department of State", "DOS", "Department of State", 11, "Executive Branch"),
        ("Department of Transportation", "DOT", "Department of Transportation", 12, "Executive Branch"),
        ("Department of the Treasury", "TREASURY", "Department of the Treasury", 13, "Executive Branch"),
        ("Department of Veterans Affairs", "VA", "Department of Veterans Affairs", 14, "Executive Branch"),
        ("Independent Agencies", "INDEPENDENT", "Independent federal agencies", 15, "Executive Branch")
    ]
    
    level_4_nodes = {}
    for name, code, description, sort_order, parent_name in level_4_data:
        parent = level_3_nodes.get(parent_name)
        if not parent:
            print(f"  ✗ Parent {parent_name} not found for {name}")
            continue
        
        existing = db.query(IndustryHierarchy).filter(
            and_(IndustryHierarchy.name == name, IndustryHierarchy.parent_id == parent.id)
        ).first()
        
        if existing:
            level_4_nodes[name] = existing
            print(f"  ✓ {name} (already exists)")
            continue
        
        hierarchy = IndustryHierarchy(
            name=name,
            code=code,
            description=description,
            level=4,
            level_name="Level 4",
            parent_id=parent.id,
            sort_order=sort_order,
            is_leaf=False,
            is_active=True
        )
        
        db.add(hierarchy)
        db.flush()
        level_4_nodes[name] = hierarchy
        print(f"  + {name}")
    
    db.commit()
    
    # Level 5: Specific agencies (examples)
    level_5_data = [
        # Department of Agriculture
        ("Food and Nutrition Service", "FNS", "Food and Nutrition Service", 1, "Department of Agriculture"),
        ("Forest Service", "FS", "Forest Service", 2, "Department of Agriculture"),
        
        # Department of Commerce
        ("National Oceanic and Atmospheric Administration", "NOAA", "National Oceanic and Atmospheric Administration", 1, "Department of Commerce"),
        ("U.S. Census Bureau", "CENSUS", "U.S. Census Bureau", 2, "Department of Commerce"),
        
        # Department of Education
        ("Office of Elementary and Secondary Education", "OESE", "Office of Elementary and Secondary Education", 1, "Department of Education"),
        ("Federal Student Aid", "FSA", "Federal Student Aid", 2, "Department of Education"),
        
        # Department of Energy
        ("National Nuclear Security Administration", "NNSA", "National Nuclear Security Administration", 1, "Department of Energy"),
        ("Office of Energy Efficiency and Renewable Energy", "EERE", "Office of Energy Efficiency and Renewable Energy", 2, "Department of Energy"),
        
        # Department of Health and Human Services
        ("Centers for Disease Control and Prevention", "CDC", "Centers for Disease Control and Prevention", 1, "Department of Health and Human Services"),
        ("National Institutes of Health", "NIH", "National Institutes of Health", 2, "Department of Health and Human Services"),
        
        # Department of Homeland Security
        ("Cybersecurity and Infrastructure Security Agency", "CISA", "Cybersecurity and Infrastructure Security Agency", 1, "Department of Homeland Security"),
        ("U.S. Immigration and Customs Enforcement", "ICE", "U.S. Immigration and Customs Enforcement", 2, "Department of Homeland Security"),
        ("U.S. Secret Service", "USSS", "U.S. Secret Service", 3, "Department of Homeland Security"),
        ("Transportation Security Administration", "TSA", "Transportation Security Administration", 4, "Department of Homeland Security"),
        ("Customs and Border Protection", "CBP", "Customs and Border Protection", 5, "Department of Homeland Security"),
        
        # Department of Housing and Urban Development
        ("Federal Housing Administration", "FHA", "Federal Housing Administration", 1, "Department of Housing and Urban Development"),
        ("Office of Public and Indian Housing", "PIH", "Office of Public and Indian Housing", 2, "Department of Housing and Urban Development"),
        
        # Department of the Interior
        ("National Park Service", "NPS", "National Park Service", 1, "Department of the Interior"),
        ("Bureau of Land Management", "BLM", "Bureau of Land Management", 2, "Department of the Interior"),
        
        # Department of Justice
        ("Federal Bureau of Investigation", "FBI", "Federal Bureau of Investigation", 1, "Department of Justice"),
        ("Drug Enforcement Administration", "DEA", "Drug Enforcement Administration", 2, "Department of Justice"),
        
        # Department of Labor
        ("Bureau of Labor Statistics", "BLS", "Bureau of Labor Statistics", 1, "Department of Labor"),
        ("Occupational Safety and Health Administration", "OSHA", "Occupational Safety and Health Administration", 2, "Department of Labor"),
        
        # Department of State
        ("Bureau of Consular Affairs", "BCA", "Bureau of Consular Affairs", 1, "Department of State"),
        ("U.S. Agency for International Development", "USAID", "U.S. Agency for International Development", 2, "Department of State"),
        
        # Department of Transportation
        ("Federal Aviation Administration", "FAA", "Federal Aviation Administration", 1, "Department of Transportation"),
        ("Federal Highway Administration", "FHWA", "Federal Highway Administration", 2, "Department of Transportation"),
        
        # Department of the Treasury
        ("Internal Revenue Service", "IRS", "Internal Revenue Service", 1, "Department of the Treasury"),
        ("U.S. Mint", "MINT", "U.S. Mint", 2, "Department of the Treasury"),
        
        # Department of Veterans Affairs
        ("Veterans Health Administration", "VHA", "Veterans Health Administration", 1, "Department of Veterans Affairs"),
        ("Veterans Benefits Administration", "VBA", "Veterans Benefits Administration", 2, "Department of Veterans Affairs"),
        
        # Independent Agencies
        ("Environmental Protection Agency", "EPA", "Environmental Protection Agency", 1, "Independent Agencies"),
        ("National Aeronautics and Space Administration", "NASA", "National Aeronautics and Space Administration", 2, "Independent Agencies"),
        ("Social Security Administration", "SSA", "Social Security Administration", 3, "Independent Agencies")
    ]
    
    for name, code, description, sort_order, parent_name in level_5_data:
        parent = level_4_nodes.get(parent_name)
        if not parent:
            print(f"  ✗ Parent {parent_name} not found for {name}")
            continue
        
        existing = db.query(IndustryHierarchy).filter(
            and_(IndustryHierarchy.name == name, IndustryHierarchy.parent_id == parent.id)
        ).first()
        
        if existing:
            print(f"  ✓ {name} (already exists)")
            continue
        
        hierarchy = IndustryHierarchy(
            name=name,
            code=code,
            description=description,
            level=5,
            level_name="Level 5",
            parent_id=parent.id,
            sort_order=sort_order,
            is_leaf=True,  # These are leaf nodes
            is_active=True
        )
        
        db.add(hierarchy)
        print(f"  + {name}")
    
    db.commit()
    print("Completed US Public Sector hierarchy creation\n")


def update_ancestor_tracking(db: Session):
    """Update all ancestor tracking columns for fast reporting."""
    print("Updating ancestor tracking...")
    
    # Get all hierarchies ordered by level
    hierarchies = db.query(IndustryHierarchy).order_by(IndustryHierarchy.level).all()
    
    for hierarchy in hierarchies:
        if hierarchy.parent_id:
            parent = db.query(IndustryHierarchy).filter(IndustryHierarchy.id == hierarchy.parent_id).first()
            if parent:
                hierarchy.root_id = parent.root_id or parent.id
                hierarchy.level1_id = parent.id if parent.level == 0 else parent.level1_id
                hierarchy.level2_id = parent.id if parent.level == 1 else parent.level2_id
                hierarchy.level3_id = parent.id if parent.level == 2 else parent.level3_id
                hierarchy.level4_id = parent.id if parent.level == 3 else parent.level4_id
        else:
            # Root node
            hierarchy.root_id = hierarchy.id
            hierarchy.level1_id = None
            hierarchy.level2_id = None
            hierarchy.level3_id = None
            hierarchy.level4_id = None
    
    db.commit()
    print("Ancestor tracking updated\n")


def main():
    """Main seeding function."""
    print("=== Industry Hierarchy Seeding Script ===\n")
    
    db = SessionLocal()
    try:
        # Create Level 0 industries
        create_level_0_industries(db)
        
        # Create US Public Sector hierarchy
        create_us_public_sector_hierarchy(db)
        
        # Update ancestor tracking
        update_ancestor_tracking(db)
        
        print("=== Seeding Complete ===")
        print("\nYou can now:")
        print("1. Use the API endpoints to explore hierarchies")
        print("2. Assign customers to specific industry categories")
        print("3. Enable LLM exploration of industry structures")
        print("4. Build frontend categorization tools")
        
    except Exception as e:
        print(f"Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
