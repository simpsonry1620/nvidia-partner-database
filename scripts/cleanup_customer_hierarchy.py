#!/usr/bin/env python3
"""
Customer Hierarchy Cleanup Script

This script fixes customer hierarchy inconsistencies where parent_customer_id is set
but the denormalized hierarchy fields (root_customer_id, level1_customer_id, etc.)
are missing or incorrect.

Problem: Customers have parent_customer_id set but not the other hierarchy levels.
Solution: Recompute all hierarchy fields based on parent relationships.

Usage:
    python scripts/cleanup_customer_hierarchy.py [--dry-run] [--verbose]

Options:
    --dry-run    Show what would be changed without making changes
    --verbose    Show detailed information about each customer processed

Requirements:
    - Database connection via Docker
    - Customer model must exist with hierarchy fields
"""

import sys
import os
import argparse
from typing import List, Dict, Tuple, Optional
from collections import defaultdict

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.database import SessionLocal


class HierarchyCleanup:
    def __init__(self, dry_run: bool = False, verbose: bool = False):
        self.dry_run = dry_run
        self.verbose = verbose
        self.stats = {
            'total_customers': 0,
            'root_customers': 0,
            'customers_with_parents': 0,
            'inconsistent_hierarchy': 0,
            'orphaned_references': 0,
            'fixed_customers': 0,
            'errors': 0
        }
        self.problems_found = []
        self.fixes_applied = []

    def analyze_hierarchy_problems(self, db: Session) -> List[Dict]:
        """Analyze the current state of customer hierarchy and identify problems."""
        print("🔍 Analyzing customer hierarchy...")
        
        # Get all active customers using raw SQL to avoid enum validation issues
        customers_query = """
            SELECT id, name, parent_customer_id, hierarchy_level, 
                   root_customer_id, level1_customer_id, level2_customer_id, level3_customer_id
            FROM customers 
            WHERE is_active = true
            ORDER BY id
        """
        
        customers = db.execute(text(customers_query)).fetchall()
        self.stats['total_customers'] = len(customers)
        
        problems = []
        
        for customer in customers:
            customer_problems = []
            
            # Check if customer has parent but missing hierarchy fields
            if customer.parent_customer_id is not None:
                self.stats['customers_with_parents'] += 1
                
                # Check if parent exists
                parent_query = """
                    SELECT id, hierarchy_level, root_customer_id, level1_customer_id, level2_customer_id
                    FROM customers 
                    WHERE id = :parent_id AND is_active = true
                """
                parent = db.execute(text(parent_query), {"parent_id": customer.parent_customer_id}).fetchone()
                
                if not parent:
                    customer_problems.append({
                        'type': 'orphaned_reference',
                        'description': f'Parent customer ID {customer.parent_customer_id} does not exist'
                    })
                    self.stats['orphaned_references'] += 1
                else:
                    # Check hierarchy consistency
                    expected_level = (parent.hierarchy_level or 0) + 1
                    expected_root = parent.root_customer_id or parent.id
                    
                    if (customer.hierarchy_level != expected_level or
                        customer.root_customer_id != expected_root or
                        customer.level1_customer_id != parent.id):
                        
                        customer_problems.append({
                            'type': 'inconsistent_hierarchy',
                            'description': f'Level {customer.hierarchy_level} should be {expected_level}, '
                                          f'root {customer.root_customer_id} should be {expected_root}',
                            'expected': {
                                'hierarchy_level': expected_level,
                                'root_customer_id': expected_root,
                                'level1_customer_id': parent.id,
                                'level2_customer_id': parent.level1_customer_id,
                                'level3_customer_id': parent.level2_customer_id
                            }
                        })
                        self.stats['inconsistent_hierarchy'] += 1
            else:
                # Root customer - should have hierarchy_level = 0 and root_customer_id = id
                self.stats['root_customers'] += 1
                if (customer.hierarchy_level != 0 or 
                    customer.root_customer_id != customer.id or
                    customer.level1_customer_id is not None):
                    
                    customer_problems.append({
                        'type': 'inconsistent_root',
                        'description': f'Root customer should have level=0, root_id={customer.id}',
                        'expected': {
                            'hierarchy_level': 0,
                            'root_customer_id': customer.id,
                            'level1_customer_id': None,
                            'level2_customer_id': None,
                            'level3_customer_id': None
                        }
                    })
                    self.stats['inconsistent_hierarchy'] += 1
            
            if customer_problems:
                problems.append({
                    'customer_id': customer.id,
                    'customer_name': customer.name,
                    'parent_customer_id': customer.parent_customer_id,
                    'current_hierarchy': {
                        'hierarchy_level': customer.hierarchy_level,
                        'root_customer_id': customer.root_customer_id,
                        'level1_customer_id': customer.level1_customer_id,
                        'level2_customer_id': customer.level2_customer_id,
                        'level3_customer_id': customer.level3_customer_id
                    },
                    'problems': customer_problems
                })
        
        self.problems_found = problems
        return problems

    def fix_customer_hierarchy(self, db: Session, customer_id: int, customer_name: str) -> bool:
        """Fix hierarchy fields for a single customer using raw SQL."""
        try:
            # Get customer data
            customer_query = """
                SELECT id, parent_customer_id, hierarchy_level, root_customer_id, 
                       level1_customer_id, level2_customer_id, level3_customer_id
                FROM customers 
                WHERE id = :customer_id AND is_active = true
            """
            customer = db.execute(text(customer_query), {"customer_id": customer_id}).fetchone()
            
            if not customer:
                print(f"❌ Customer {customer_id} not found")
                return False
            
            if customer.parent_customer_id is None:
                # Root customer
                update_query = """
                    UPDATE customers 
                    SET hierarchy_level = 0,
                        root_customer_id = :customer_id,
                        level1_customer_id = NULL,
                        level2_customer_id = NULL,
                        level3_customer_id = NULL,
                        updated_at = NOW()
                    WHERE id = :customer_id
                """
                db.execute(text(update_query), {"customer_id": customer_id})
            else:
                # Has parent - get parent
                parent_query = """
                    SELECT id, hierarchy_level, root_customer_id, level1_customer_id, level2_customer_id
                    FROM customers 
                    WHERE id = :parent_id AND is_active = true
                """
                parent = db.execute(text(parent_query), {"parent_id": customer.parent_customer_id}).fetchone()
                
                if not parent:
                    # Orphaned reference - treat as root
                    update_query = """
                        UPDATE customers 
                        SET hierarchy_level = 0,
                            root_customer_id = :customer_id,
                            level1_customer_id = NULL,
                            level2_customer_id = NULL,
                            level3_customer_id = NULL,
                            updated_at = NOW()
                        WHERE id = :customer_id
                    """
                    db.execute(text(update_query), {"customer_id": customer_id})
                else:
                    # Ensure parent has correct hierarchy first
                    if parent.root_customer_id is None:
                        self.fix_customer_hierarchy(db, parent.id, "Parent Customer")
                    
                    # Set hierarchy based on parent
                    new_level = (parent.hierarchy_level or 0) + 1
                    new_root = parent.root_customer_id or parent.id
                    
                    update_query = """
                        UPDATE customers 
                        SET hierarchy_level = :new_level,
                            root_customer_id = :new_root,
                            level1_customer_id = :parent_id,
                            level2_customer_id = :parent_level1,
                            level3_customer_id = :parent_level2,
                            updated_at = NOW()
                        WHERE id = :customer_id
                    """
                    db.execute(text(update_query), {
                        "customer_id": customer_id,
                        "new_level": new_level,
                        "new_root": new_root,
                        "parent_id": parent.id,
                        "parent_level1": parent.level1_customer_id,
                        "parent_level2": parent.level2_customer_id
                    })
            
            if not self.dry_run:
                db.commit()
            
            return True
            
        except Exception as e:
            print(f"❌ Error fixing customer {customer_id} ({customer_name}): {e}")
            self.stats['errors'] += 1
            if not self.dry_run:
                db.rollback()
            return False

    def fix_all_hierarchies(self, db: Session) -> int:
        """Fix hierarchy for all customers with problems."""
        print(f"\n🔧 {'Analyzing' if self.dry_run else 'Fixing'} customer hierarchies...")
        
        if not self.problems_found:
            print("✅ No hierarchy problems found!")
            return 0
        
        # Process root customers first, then children
        root_customers = [p for p in self.problems_found if p['parent_customer_id'] is None]
        child_customers = [p for p in self.problems_found if p['parent_customer_id'] is not None]
        
        # Sort child customers by hierarchy level to process parents first
        child_customers.sort(key=lambda x: x['current_hierarchy']['hierarchy_level'])
        
        all_customers_to_fix = root_customers + child_customers
        
        for problem in all_customers_to_fix:
            if self.verbose:
                print(f"Processing customer {problem['customer_id']}: {problem['customer_name']}")
            
            success = self.fix_customer_hierarchy(db, problem['customer_id'], problem['customer_name'])
            if success:
                self.stats['fixed_customers'] += 1
                self.fixes_applied.append({
                    'customer_id': problem['customer_id'],
                    'customer_name': problem['customer_name'],
                    'action': 'Fixed hierarchy fields'
                })
        
        return self.stats['fixed_customers']

    def validate_hierarchy(self, db: Session) -> bool:
        """Validate that all hierarchies are now consistent."""
        print("\n✅ Validating hierarchy consistency...")
        
        # Re-analyze to check if problems are fixed
        remaining_problems = self.analyze_hierarchy_problems(db)
        
        if remaining_problems:
            print(f"❌ {len(remaining_problems)} customers still have hierarchy problems:")
            for problem in remaining_problems[:5]:  # Show first 5
                print(f"  - {problem['customer_id']}: {problem['customer_name']}")
            if len(remaining_problems) > 5:
                print(f"  ... and {len(remaining_problems) - 5} more")
            return False
        else:
            print("✅ All customer hierarchies are now consistent!")
            return True

    def print_statistics(self):
        """Print comprehensive statistics about the cleanup."""
        print("\n" + "="*60)
        print("📊 HIERARCHY CLEANUP STATISTICS")
        print("="*60)
        
        print(f"Total customers analyzed: {self.stats['total_customers']}")
        print(f"Root customers: {self.stats['root_customers']}")
        print(f"Customers with parents: {self.stats['customers_with_parents']}")
        print(f"Customers with hierarchy problems: {self.stats['inconsistent_hierarchy']}")
        print(f"Orphaned parent references: {self.stats['orphaned_references']}")
        print(f"Customers fixed: {self.stats['fixed_customers']}")
        print(f"Errors encountered: {self.stats['errors']}")
        
        if self.problems_found:
            print(f"\n🔍 Problems found: {len(self.problems_found)}")
            if self.verbose:
                for problem in self.problems_found[:10]:  # Show first 10
                    print(f"  - {problem['customer_id']}: {problem['customer_name']}")
                    for p in problem['problems']:
                        print(f"    • {p['type']}: {p['description']}")
        
        if self.fixes_applied:
            print(f"\n🔧 Fixes applied: {len(self.fixes_applied)}")
            if self.verbose:
                for fix in self.fixes_applied[:10]:  # Show first 10
                    print(f"  - {fix['customer_id']}: {fix['customer_name']} - {fix['action']}")

    def run_cleanup(self):
        """Run the complete hierarchy cleanup process."""
        print("🚀 Starting Customer Hierarchy Cleanup")
        print(f"Mode: {'DRY RUN' if self.dry_run else 'LIVE EXECUTION'}")
        print("="*60)
        
        db = SessionLocal()
        try:
            # Phase 1: Analysis
            problems = self.analyze_hierarchy_problems(db)
            
            if not problems:
                print("✅ No hierarchy problems found!")
                return True
            
            print(f"Found {len(problems)} customers with hierarchy problems")
            
            # Phase 2: Fix
            fixed_count = self.fix_all_hierarchies(db)
            
            # Phase 3: Validation (only in live mode)
            if not self.dry_run:
                validation_success = self.validate_hierarchy(db)
            else:
                validation_success = True
                print("\n🔍 Dry run completed - no changes made")
            
            # Phase 4: Reporting
            self.print_statistics()
            
            return validation_success
            
        except Exception as e:
            print(f"❌ Cleanup failed: {e}")
            return False
        finally:
            db.close()


def main():
    parser = argparse.ArgumentParser(description='Clean up customer hierarchy inconsistencies')
    parser.add_argument('--dry-run', action='store_true', 
                       help='Show what would be changed without making changes')
    parser.add_argument('--verbose', action='store_true',
                       help='Show detailed information about each customer processed')
    
    args = parser.parse_args()
    
    cleanup = HierarchyCleanup(dry_run=args.dry_run, verbose=args.verbose)
    success = cleanup.run_cleanup()
    
    if success:
        print("\n🎉 Hierarchy cleanup completed successfully!")
        if args.dry_run:
            print("💡 Run without --dry-run to apply the fixes")
        sys.exit(0)
    else:
        print("\n❌ Hierarchy cleanup failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()
