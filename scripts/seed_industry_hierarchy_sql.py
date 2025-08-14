#!/usr/bin/env python3
"""
Industry Hierarchy Seeding Script (Direct SQL Version)

This script populates the industry_hierarchies table with:
1. Level 0: 20 top-level industries
2. US Public Sector: Complete hierarchical breakdown

Uses direct SQL to avoid SQLAlchemy relationship conflicts.
"""

import psycopg2
import os
from datetime import datetime


def get_db_connection():
    """Get database connection using Docker network."""
    return psycopg2.connect(
        host='nvidia-partner-postgres',  # Docker service name
        port=5432,
        database='nvidia_partner_db',
        user='postgres',
        password='postgres'
    )


def create_level_0_industries(conn):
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
    cursor = conn.cursor()
    
    for i, name in enumerate(level_0_industries):
        # Check if already exists
        cursor.execute(
            "SELECT id FROM industry_hierarchies WHERE name = %s",
            (name,)
        )
        
        if cursor.fetchone():
            print(f"  ✓ {name} (already exists)")
            continue
        
        # Create new industry
        cursor.execute("""
            INSERT INTO industry_hierarchies 
            (name, code, description, level, level_name, parent_id, sort_order, is_leaf, is_active, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (
            name,
            name.upper().replace(" ", "_").replace(",", "").replace("-", "_"),
            f"Top-level industry category: {name}",
            0,
            "Level 0",
            None,
            i + 1,
            False,
            True,
            datetime.now()
        ))
        print(f"  + {name}")
    
    conn.commit()
    cursor.close()
    print(f"Created {len(level_0_industries)} Level 0 industries\n")


def create_us_public_sector_hierarchy(conn):
    """Create the complete US Public Sector hierarchy."""
    print("Creating US Public Sector hierarchy...")
    cursor = conn.cursor()
    
    # Get US Public Sector root
    cursor.execute(
        "SELECT id FROM industry_hierarchies WHERE name = 'US Public Sector'"
    )
    us_public_sector = cursor.fetchone()
    
    if not us_public_sector:
        print("  ✗ US Public Sector root not found. Run Level 0 creation first.")
        return
    
    us_public_sector_id = us_public_sector[0]
    
    # Level 1: US Federal, State Local and Education
    level_1_data = [
        ("US Federal", "US_FED", "Federal government agencies and departments", 1),
        ("State Local and Education", "SLED", "State, local government and education institutions", 2)
    ]
    
    for name, code, description, sort_order in level_1_data:
        # Check if exists
        cursor.execute(
            "SELECT id FROM industry_hierarchies WHERE name = %s",
            (name,)
        )
        
        if cursor.fetchone():
            print(f"  ✓ {name} (already exists)")
            continue
        
        # Create Level 1
        cursor.execute("""
            INSERT INTO industry_hierarchies 
            (name, code, description, level, level_name, parent_id, root_id, level1_id, sort_order, is_leaf, is_active, created_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (
            name, code, description, 1, "Level 1", 
            us_public_sector_id, us_public_sector_id, us_public_sector_id,
            sort_order, False, True, datetime.now()
        ))
        
        level1_id = cursor.fetchone()[0]
        print(f"  + {name}")
        
        # Update root record with level1_id
        cursor.execute("""
            UPDATE industry_hierarchies 
            SET level1_id = %s 
            WHERE id = %s
        """, (level1_id, us_public_sector_id))
        
        # Create Level 2 for US Federal
        if name == "US Federal":
            level_2_data = [
                ("Civilian", "CIV", "Civilian federal agencies", 1),
                ("Department of Defense", "DOD", "Department of Defense and military", 2),
                ("Intelligence Community", "IC", "Intelligence agencies and organizations", 3)
            ]
            
            for l2_name, l2_code, l2_desc, l2_sort in level_2_data:
                cursor.execute("""
                    INSERT INTO industry_hierarchies 
                    (name, code, description, level, level_name, parent_id, root_id, level1_id, level2_id, sort_order, is_leaf, is_active, created_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                """, (
                    l2_name, l2_code, l2_desc, 2, "Level 2",
                    level1_id, us_public_sector_id, level1_id, level1_id,
                    l2_sort, False, True, datetime.now()
                ))
                
                level2_id = cursor.fetchone()[0]
                print(f"    + {l2_name}")
                
                # Update level1 record with level2_id
                cursor.execute("""
                    UPDATE industry_hierarchies 
                    SET level2_id = %s 
                    WHERE id = %s
                """, (level2_id, level1_id))
                
                # Create Level 3 for Department of Defense
                if l2_name == "Department of Defense":
                    level_3_data = [
                        ("Army", "ARMY", "US Army", 1),
                        ("Navy", "NAVY", "US Navy", 2),
                        ("Air Force", "AF", "US Air Force", 3),
                        ("Marine Corps", "MARINES", "US Marine Corps", 4),
                        ("Space Force", "SPACE", "US Space Force", 5),
                        ("Joint Commands", "JOINT", "Joint military commands", 6)
                    ]
                    
                    for l3_name, l3_code, l3_desc, l3_sort in level_3_data:
                        cursor.execute("""
                            INSERT INTO industry_hierarchies 
                            (name, code, description, level, level_name, parent_id, root_id, level1_id, level2_id, level3_id, sort_order, is_leaf, is_active, created_at)
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                            RETURNING id
                        """, (
                            l3_name, l3_code, l3_desc, 3, "Level 3",
                            level2_id, us_public_sector_id, level1_id, level2_id, level2_id,
                            l3_sort, True, True, datetime.now()
                        ))
                        
                        level3_id = cursor.fetchone()[0]
                        print(f"      + {l3_name}")
                        
                        # Update level2 record with level3_id
                        cursor.execute("""
                            UPDATE industry_hierarchies 
                            SET level3_id = %s 
                            WHERE id = %s
                        """, (level3_id, level2_id))
    
    conn.commit()
    cursor.close()
    print("US Public Sector hierarchy created successfully!\n")


def main():
    """Main seeding function."""
    print("=== Industry Hierarchy Seeding Script (Direct SQL) ===")
    
    try:
        conn = get_db_connection()
        print("Database connection established.")
        
        create_level_0_industries(conn)
        create_us_public_sector_hierarchy(conn)
        
        print("Industry hierarchy seeding completed successfully!")
        
    except Exception as e:
        print(f"Error during seeding: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'conn' in locals():
            conn.close()
            print("Database connection closed.")


if __name__ == "__main__":
    main()
