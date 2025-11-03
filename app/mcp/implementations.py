"""
MCP Tool Implementation Wrappers

Wraps existing FastAPI endpoint logic with MCP-compatible interfaces.
"""

from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session, load_only
from sqlalchemy import text, func, or_
from app.db.database import get_db
from app.models.partner import Partner
from app.models.customer import Customer
from app.models.account_manager import AccountManager
from app.models.genai_scorecard import GenAIScorecard
from app.models.event import Event
from app.models.event_attendance import EventAttendance
from app.models.nvidia_employee import NvidiaEmployee
from app.models.nvidia_employee_assignment import NvidiaEmployeeAssignment
from app.models.enums import PartnerType, PartnerTier, CustomerType, Industry, TeamRole
from .utils import MCPResponseFormatter, MCPErrorHandler


class MCPToolImplementations:
    """
    Implementation of all MCP tools
    
    Wraps existing FastAPI endpoint logic with MCP-compatible interfaces
    """
    
    def __init__(self):
        self.formatter = MCPResponseFormatter()
        self.error_handler = MCPErrorHandler()
    
    # Partner Tools
    async def get_partners(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """MCP wrapper for partner retrieval"""
        db = None
        try:
            # Extract and validate parameters
            partner_type = params.get("partner_type")
            partner_tier = params.get("partner_tier")
            industry = params.get("industry")
            limit = params.get("limit", 100)
            offset = params.get("offset", 0)
            
            # Get database session
            db = next(get_db())
            
            # Build raw SQL selecting only existing columns
            where_conditions = ["is_active = true"]
            query_params: Dict[str, Any] = {"skip": offset, "limit": limit}

            if partner_type:
                where_conditions.append("partner_type = :partner_type")
                query_params["partner_type"] = partner_type
            if partner_tier:
                where_conditions.append("partner_tier = :partner_tier")
                query_params["partner_tier"] = partner_tier
            if industry:
                # Check if provided industry is present in primary_industries array
                where_conditions.append(":industry = ANY(primary_industries)")
                query_params["industry"] = industry

            where_clause = " AND ".join(where_conditions)

            sql = f"""
                SELECT 
                    id, name, company_name, email, phone,
                    partner_type, partner_tier, primary_industries,
                    country, annual_revenue,
                    created_at, updated_at
                FROM partners
                WHERE {where_clause}
                ORDER BY id
                OFFSET :skip LIMIT :limit
            """

            result = db.execute(text(sql), query_params)

            # Convert rows to list of dicts
            partners_data = [dict(row._mapping) for row in result]
            
            # Format response for MCP
            return self.formatter.format_partners_response(partners_data)
            
        except Exception as e:
            return self.error_handler.handle_error("get_partners", str(e))
        finally:
            if db:
                db.close()
    
    async def get_partner_by_id(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """MCP wrapper for partner retrieval by ID"""
        db = None
        try:
            partner_id = params.get("partner_id")
            if not partner_id:
                raise ValueError("partner_id is required")
            
            db = next(get_db())
            sql = """
                SELECT 
                    id, name, company_name, email, phone,
                    partner_type, partner_tier, primary_industries,
                    country, annual_revenue,
                    created_at, updated_at
                FROM partners
                WHERE id = :partner_id AND is_active = true
            """
            row = db.execute(text(sql), {"partner_id": partner_id}).first()

            if not row:
                return self.error_handler.handle_error("get_partner_by_id", "Partner not found")
            
            partner_data = dict(row._mapping)
            return {
                "success": True,
                "data": partner_data
            }
            
        except Exception as e:
            return self.error_handler.handle_error("get_partner_by_id", str(e))
        finally:
            if db:
                db.close()

    # Team of Four Tools
    async def search_nvidia_employees(self, params: Dict[str, Any]) -> Dict[str, Any]:
        db = None
        try:
            name = params.get("name")
            active_only = params.get("active_only", True)
            limit = params.get("limit", 50)
            db = next(get_db())
            query = db.query(NvidiaEmployee)
            if active_only:
                query = query.filter(NvidiaEmployee.is_active == True)
            if name:
                like = f"%{name.lower()}%"
                query = query.filter(func.lower(NvidiaEmployee.name).like(like))
            employees = query.order_by(NvidiaEmployee.name.asc()).limit(limit).all()
            data = [{
                "id": e.id,
                "name": e.name,
                "title": e.title,
                "organization": e.organization,
                "is_active": e.is_active
            } for e in employees]
            return {"success": True, "data": data, "count": len(data)}
        except Exception as e:
            return self.error_handler.handle_error("search_nvidia_employees", str(e))
        finally:
            if db:
                db.close()

    async def get_partner_team_of_four(self, params: Dict[str, Any]) -> Dict[str, Any]:
        db = None
        try:
            partner_id = params.get("partner_id")
            if not partner_id:
                raise ValueError("partner_id is required")
            db = next(get_db())
            partner = db.query(Partner).filter(Partner.id == partner_id, Partner.is_active == True).first()
            if not partner:
                return self.error_handler.handle_error("get_partner_team_of_four", "Partner not found")
            assignments = db.query(NvidiaEmployeeAssignment).filter(
                NvidiaEmployeeAssignment.partner_id == partner_id,
                NvidiaEmployeeAssignment.is_active == True
            ).all()
            roles = {role.value: None for role in TeamRole}
            for a in assignments:
                try:
                    role_enum = TeamRole(a.team_role)
                except ValueError:
                    continue
                emp = db.query(NvidiaEmployee).filter(NvidiaEmployee.id == a.employee_id).first()
                if emp:
                    roles[role_enum.value] = {
                        "id": emp.id,
                        "name": emp.name,
                        "title": emp.title,
                        "organization": emp.organization
                    }
            return {"success": True, "data": {"partner_id": partner_id, "roles": roles}}
        except Exception as e:
            return self.error_handler.handle_error("get_partner_team_of_four", str(e))
        finally:
            if db:
                db.close()

    async def get_partners_by_employee(self, params: Dict[str, Any]) -> Dict[str, Any]:
        db = None
        try:
            identifier = params.get("employee_identifier")
            roles_param = params.get("roles")
            active_only = params.get("active_only", True)
            if not identifier:
                raise ValueError("employee_identifier is required")
            db = next(get_db())
            # Resolve employee id
            employee_id: Optional[int] = None
            if isinstance(identifier, int) or (isinstance(identifier, str) and identifier.isdigit()):
                employee_id = int(identifier)
                exists = db.query(NvidiaEmployee.id).filter(NvidiaEmployee.id == employee_id).first()
                if not exists:
                    return self.error_handler.handle_error("get_partners_by_employee", "Employee not found")
            else:
                # resolve by name exact, case-insensitive
                matches = db.query(NvidiaEmployee).filter(func.lower(NvidiaEmployee.name) == identifier.lower()).all()
                if not matches:
                    return self.error_handler.handle_error("get_partners_by_employee", "Employee not found")
                if len(matches) > 1:
                    return self.error_handler.handle_error("get_partners_by_employee", "Multiple employees match name; please disambiguate")
                employee_id = matches[0].id
            # Roles
            role_values: Optional[List[str]] = None
            if roles_param:
                try:
                    role_values = [TeamRole[r].value for r in roles_param]
                except Exception:
                    return self.error_handler.handle_error("get_partners_by_employee", "Invalid role in roles list")
            # Query
            q = db.query(NvidiaEmployeeAssignment.partner_id).filter(NvidiaEmployeeAssignment.employee_id == employee_id, NvidiaEmployeeAssignment.partner_id.isnot(None))
            if active_only:
                q = q.filter(NvidiaEmployeeAssignment.is_active == True)
            if role_values:
                q = q.filter(NvidiaEmployeeAssignment.team_role.in_(role_values))
            partner_ids = [pid for (pid,) in q.distinct().all() if pid is not None]
            partners = []
            if partner_ids:
                partners = (
                    db.query(Partner)
                    .options(
                        load_only(
                            Partner.id,
                            Partner.name,
                            Partner.company_name,
                            Partner.email,
                            Partner.phone,
                            Partner.partner_type,
                            Partner.partner_tier,
                            Partner.primary_industries,
                            Partner.country,
                            Partner.annual_revenue,
                            Partner.created_at,
                            Partner.updated_at,
                        )
                    )
                    .filter(Partner.id.in_(partner_ids), Partner.is_active == True)
                    .all()
                )
            data = [self._partner_to_dict(p) for p in partners]
            return {"success": True, "data": data, "count": len(data)}
        except Exception as e:
            return self.error_handler.handle_error("get_partners_by_employee", str(e))
        finally:
            if db:
                db.close()

    # Customer Tools
    async def get_customers(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """MCP wrapper for customer retrieval"""
        db = None
        try:
            # Extract parameters
            customer_type = params.get("customer_type")
            industry = params.get("industry")
            hierarchy_level = params.get("hierarchy_level")
            parent_customer_id = params.get("parent_customer_id")
            company_size = params.get("company_size")
            limit = params.get("limit", 100)
            offset = params.get("offset", 0)
            
            # Get database session
            db = next(get_db())
            
            # Build query using raw SQL to avoid enum validation issues
            where_conditions = ["is_active = true"]
            query_params = {"skip": offset, "limit": limit}
            
            if hierarchy_level is not None:
                where_conditions.append("hierarchy_level = :hierarchy_level")
                query_params["hierarchy_level"] = hierarchy_level
            
            if parent_customer_id:
                where_conditions.append("parent_customer_id = :parent_customer_id")
                query_params["parent_customer_id"] = parent_customer_id
            
            where_clause = " AND ".join(where_conditions)
            
            sql = f"""
                SELECT 
                    id, name, email, phone, address, city, state, country, website,
                    sub_industry, revenue, employees,
                    parent_customer_id, partner_referral, customer_since,
                    hierarchy_level, root_customer_id, level1_customer_id, 
                    level2_customer_id, level3_customer_id,
                    created_at, updated_at, is_active
                FROM customers 
                WHERE {where_clause}
                ORDER BY id
                OFFSET :skip LIMIT :limit
            """
            
            result = db.execute(text(sql), query_params)
            
            # Convert rows to list of dicts
            customers_data = []
            for row in result:
                customer_dict = dict(row._mapping)
                customers_data.append(customer_dict)
            
            return self.formatter.format_customers_response(customers_data)
            
        except Exception as e:
            return self.error_handler.handle_error("get_customers", str(e))
        finally:
            if db:
                db.close()
    
    async def get_customer_by_id(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """MCP wrapper for customer retrieval by ID"""
        db = None
        try:
            customer_id = params.get("customer_id")
            if not customer_id:
                raise ValueError("customer_id is required")
            
            db = next(get_db())
            
            sql = """
                SELECT 
                    id, name, email, phone, address, city, state, country, website,
                    sub_industry, revenue, employees,
                    parent_customer_id, partner_referral, customer_since,
                    hierarchy_level, root_customer_id, level1_customer_id, 
                    level2_customer_id, level3_customer_id,
                    created_at, updated_at, is_active
                FROM customers 
                WHERE id = :customer_id AND is_active = true
            """
            
            result = db.execute(text(sql), {"customer_id": customer_id})
            row = result.first()
            
            if not row:
                return self.error_handler.handle_error("get_customer_by_id", "Customer not found")
            
            customer_data = dict(row._mapping)
            return {
                "success": True,
                "data": customer_data
            }
            
        except Exception as e:
            return self.error_handler.handle_error("get_customer_by_id", str(e))
        finally:
            if db:
                db.close()
    
    async def get_customer_hierarchy(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get complete customer hierarchy tree"""
        db = None
        try:
            customer_id = params.get("customer_id")
            max_depth = params.get("max_depth", 3)
            include_metrics = params.get("include_metrics", False)
            
            if not customer_id:
                raise ValueError("customer_id is required")
            
            db = next(get_db())
            
            # Get the root customer and all descendants
            sql = """
                WITH RECURSIVE customer_tree AS (
                    -- Base case: start with the requested customer
                    SELECT 
                        id, name, parent_customer_id, hierarchy_level,
                        revenue, employees
                    FROM customers
                    WHERE id = :customer_id AND is_active = true
                    
                    UNION ALL
                    
                    -- Recursive case: get all children
                    SELECT 
                        c.id, c.name, c.parent_customer_id, c.hierarchy_level,
                        c.revenue, c.employees
                    FROM customers c
                    INNER JOIN customer_tree ct ON c.parent_customer_id = ct.id
                    WHERE c.is_active = true AND c.hierarchy_level <= :max_depth
                )
                SELECT * FROM customer_tree ORDER BY hierarchy_level, id
            """
            
            result = db.execute(text(sql), {
                "customer_id": customer_id,
                "max_depth": max_depth
            })
            
            # Build hierarchy tree
            rows = list(result)
            if not rows:
                return self.error_handler.handle_error("get_customer_hierarchy", "Customer not found")
            
            hierarchy_data = {
                "root_customer_id": customer_id,
                "max_depth": max_depth,
                "customers": [dict(row._mapping) for row in rows]
            }
            
            return self.formatter.format_hierarchy_response(hierarchy_data)
            
        except Exception as e:
            return self.error_handler.handle_error("get_customer_hierarchy", str(e))
        finally:
            if db:
                db.close()
    
    # Analytics Tools
    async def get_industry_analysis(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze partner and customer distribution across industries"""
        db = None
        try:
            analysis_type = params.get("analysis_type", "both")
            include_metrics = params.get("include_metrics", True)
            
            db = next(get_db())
            analysis_result = {}
            
            if analysis_type in ["partners", "both"]:
                # Analyze partners by industry
                # Note: primary_industries is an ARRAY column, so we need to unnest it
                partner_sql = """
                    SELECT 
                        unnest(primary_industries) as industry,
                        COUNT(*) as count,
                        AVG(annual_revenue) as avg_revenue
                    FROM partners
                    WHERE is_active = true AND primary_industries IS NOT NULL
                    GROUP BY industry
                    ORDER BY count DESC
                """
                result = db.execute(text(partner_sql))
                analysis_result["partners"] = [dict(row._mapping) for row in result]
            
            if analysis_type in ["customers", "both"]:
                # Analyze customers by industry
                customer_sql = """
                    SELECT 
                        industry,
                        COUNT(*) as count,
                        AVG(revenue) as avg_revenue,
                        SUM(employees) as total_employees
                    FROM customers
                    WHERE is_active = true AND industry IS NOT NULL
                    GROUP BY industry
                    ORDER BY count DESC
                """
                result = db.execute(text(customer_sql))
                analysis_result["customers"] = [dict(row._mapping) for row in result]
            
            return self.formatter.format_analysis_response(analysis_result)
            
        except Exception as e:
            return self.error_handler.handle_error("get_industry_analysis", str(e))
        finally:
            if db:
                db.close()
    
    async def get_partner_statistics(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get aggregate statistics about partners"""
        db = None
        try:
            group_by = params.get("group_by", "all")
            db = next(get_db())
            stats = {}
            
            # Total count
            total_count = db.query(func.count(Partner.id)).filter(Partner.is_active == True).scalar()
            stats["total_partners"] = total_count
            
            if group_by in ["type", "all"]:
                # Group by partner type
                type_stats = db.query(
                    Partner.partner_type,
                    func.count(Partner.id).label('count')
                ).filter(Partner.is_active == True).group_by(Partner.partner_type).all()
                stats["by_type"] = {str(pt): count for pt, count in type_stats if pt}
            
            if group_by in ["tier", "all"]:
                # Group by partner tier
                tier_stats = db.query(
                    Partner.partner_tier,
                    func.count(Partner.id).label('count')
                ).filter(Partner.is_active == True).group_by(Partner.partner_tier).all()
                stats["by_tier"] = {str(tier): count for tier, count in tier_stats if tier}
            
            return {
                "success": True,
                "data": stats
            }
            
        except Exception as e:
            return self.error_handler.handle_error("get_partner_statistics", str(e))
        finally:
            if db:
                db.close()
    
    async def get_customer_statistics(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get aggregate statistics about customers"""
        db = None
        try:
            group_by = params.get("group_by", "all")
            db = next(get_db())
            
            # Use raw SQL to avoid enum issues
            sql = """
                SELECT 
                    COUNT(*) as total_customers,
                    COUNT(DISTINCT hierarchy_level) as hierarchy_levels,
                    AVG(revenue) as avg_revenue,
                    SUM(employees) as total_employees
                FROM customers
                WHERE is_active = true
            """
            
            result = db.execute(text(sql))
            row = result.first()
            stats = dict(row._mapping) if row else {}
            
            return {
                "success": True,
                "data": stats
            }
            
        except Exception as e:
            return self.error_handler.handle_error("get_customer_statistics", str(e))
        finally:
            if db:
                db.close()
    
    # Account Manager Tools
    async def get_account_managers(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Retrieve account managers"""
        db = None
        try:
            role = params.get("role")
            include_assignments = params.get("include_assignments", False)
            limit = params.get("limit", 100)
            
            db = next(get_db())
            query = db.query(AccountManager).filter(AccountManager.is_active == True)
            
            if role:
                query = query.filter(AccountManager.role == role)
            
            account_managers = query.limit(limit).all()
            am_data = [self._account_manager_to_dict(am) for am in account_managers]
            
            return {
                "success": True,
                "data": {
                    "account_managers": am_data,
                    "count": len(am_data)
                }
            }
            
        except Exception as e:
            return self.error_handler.handle_error("get_account_managers", str(e))
        finally:
            if db:
                db.close()
    
    # GenAI Scorecard Tools
    async def get_genai_scorecards(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Retrieve GenAI scorecards"""
        db = None
        try:
            partner_id = params.get("partner_id")
            min_total_score = params.get("min_total_score")
            limit = params.get("limit", 100)
            
            db = next(get_db())
            query = db.query(GenAIScorecard).filter(GenAIScorecard.is_active == True)
            
            if partner_id:
                query = query.filter(GenAIScorecard.partner_id == partner_id)
            if min_total_score:
                query = query.filter(GenAIScorecard.total_score >= min_total_score)
            
            scorecards = query.limit(limit).all()
            scorecard_data = [self._scorecard_to_dict(sc) for sc in scorecards]
            
            return {
                "success": True,
                "data": {
                    "scorecards": scorecard_data,
                    "count": len(scorecard_data)
                }
            }
            
        except Exception as e:
            return self.error_handler.handle_error("get_genai_scorecards", str(e))
        finally:
            if db:
                db.close()
    
    # Event Tools
    async def get_events(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Retrieve events"""
        db = None
        try:
            name = params.get("name")
            event_type = params.get("event_type")
            start_date = params.get("start_date")
            end_date = params.get("end_date")
            limit = params.get("limit", 100)
            
            db = next(get_db())
            query = db.query(Event).filter(Event.is_active == True)
            
            if name:
                query = query.filter(Event.name.ilike(f"%{name}%"))
            if event_type:
                query = query.filter(Event.event_type == event_type)
            if start_date:
                query = query.filter(Event.start_date >= start_date)
            if end_date:
                query = query.filter(Event.end_date <= end_date)
            
            events = query.limit(limit).all()
            event_data = [self._event_to_dict(e) for e in events]
            
            return {
                "success": True,
                "data": {
                    "events": event_data,
                    "count": len(event_data)
                }
            }
            
        except Exception as e:
            return self.error_handler.handle_error("get_events", str(e))
        finally:
            if db:
                db.close()
    
    async def get_event_attendance(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get event attendance records"""
        db = None
        try:
            event_id = params.get("event_id")
            partner_id = params.get("partner_id")
            customer_id = params.get("customer_id")
            company_name = params.get("company_name")
            participation_type = params.get("participation_type")
            
            db = next(get_db())
            query = db.query(EventAttendance).filter(EventAttendance.is_active == True)
            
            # Join with partners and customers if we need to search by company name
            if company_name:
                query = query.outerjoin(Partner, EventAttendance.partner_id == Partner.id)
                query = query.outerjoin(Customer, EventAttendance.customer_id == Customer.id)
                
                # Search across company_name field and linked partner/customer names
                query = query.filter(
                    or_(
                        EventAttendance.company_name.ilike(f"%{company_name}%"),
                        Partner.name.ilike(f"%{company_name}%"),
                        Partner.company_name.ilike(f"%{company_name}%"),
                        Customer.name.ilike(f"%{company_name}%")
                    )
                )
            
            if event_id:
                query = query.filter(EventAttendance.event_id == event_id)
            if partner_id:
                query = query.filter(EventAttendance.partner_id == partner_id)
            if customer_id:
                query = query.filter(EventAttendance.customer_id == customer_id)
            if participation_type:
                query = query.filter(EventAttendance.participation_type == participation_type)
            
            attendance = query.all()
            attendance_data = [self._attendance_to_dict(a) for a in attendance]
            
            return {
                "success": True,
                "data": {
                    "attendance": attendance_data,
                    "count": len(attendance_data)
                }
            }
            
        except Exception as e:
            return self.error_handler.handle_error("get_event_attendance", str(e))
        finally:
            if db:
                db.close()
    
    # Helper methods to convert SQLAlchemy objects to dicts
    def _partner_to_dict(self, partner: Partner) -> Dict[str, Any]:
        """Convert Partner object to dictionary"""
        return {
            "id": partner.id,
            "name": partner.name,
            "company_name": partner.company_name,
            "email": partner.email,
            "phone": partner.phone,
            "partner_type": str(partner.partner_type) if partner.partner_type else None,
            "partner_tier": str(partner.partner_tier) if partner.partner_tier else None,
            "primary_industries": partner.primary_industries,
            "country": partner.country,
            "annual_revenue": partner.annual_revenue,
            "created_at": partner.created_at.isoformat() if partner.created_at else None,
            "updated_at": partner.updated_at.isoformat() if partner.updated_at else None
        }
    
    def _account_manager_to_dict(self, am: AccountManager) -> Dict[str, Any]:
        """Convert AccountManager object to dictionary"""
        return {
            "id": am.id,
            "name": am.name,
            "role": str(am.role) if am.role else None,
            "created_at": am.created_at.isoformat() if am.created_at else None
        }
    
    def _scorecard_to_dict(self, sc: GenAIScorecard) -> Dict[str, Any]:
        """Convert GenAIScorecard object to dictionary"""
        return {
            "id": sc.id,
            "partner_id": sc.partner_id,
            "total_score": sc.total_score,
            "created_at": sc.created_at.isoformat() if sc.created_at else None
        }
    
    def _event_to_dict(self, event: Event) -> Dict[str, Any]:
        """Convert Event object to dictionary"""
        return {
            "id": event.id,
            "name": event.name,
            "event_code": event.event_code,
            "description": event.description,
            "event_type": str(event.event_type) if event.event_type else None,
            "start_date": event.start_date.isoformat() if event.start_date else None,
            "end_date": event.end_date.isoformat() if event.end_date else None,
            "location": event.location,
            "venue": event.venue,
            "city": event.city,
            "state": event.state,
            "country": event.country,
            "is_virtual": event.is_virtual,
            "expected_attendees": event.expected_attendees,
            "actual_attendees": event.actual_attendees,
            "created_at": event.created_at.isoformat() if event.created_at else None
        }
    
    def _attendance_to_dict(self, attendance: EventAttendance) -> Dict[str, Any]:
        """Convert EventAttendance object to dictionary"""
        return {
            "id": attendance.id,
            "event_id": attendance.event_id,
            "partner_id": attendance.partner_id,
            "customer_id": attendance.customer_id,
            "company_name": attendance.company_name,
            "participation_type": str(attendance.participation_type) if attendance.participation_type else None,
            "registration_status": str(attendance.registration_status) if attendance.registration_status else None,
            "registered": attendance.registered,
            "attended": attendance.attended,
            "sponsorship_level": str(attendance.sponsorship_level) if attendance.sponsorship_level else None,
            "booth_number": attendance.booth_number,
            "booth_size": attendance.booth_size,
            "exhibit_category": attendance.exhibit_category,
            "sessions_attended": attendance.sessions_attended,
            "meetings_scheduled": attendance.meetings_scheduled,
            "notes": attendance.notes,
            "created_at": attendance.created_at.isoformat() if attendance.created_at else None
        }

