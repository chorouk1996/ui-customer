"""Customer database tools - MCP-style tools for customer operations."""
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from .base import BaseTool, ToolDefinition, ToolResult, ToolStatus
from database.models import Customer, Note, Interaction
from database.connection import SessionLocal


class CustomerTools(BaseTool):
    """Tools for customer database operations."""
    
    @property
    def name(self) -> str:
        return "customer_database"
    
    @property
    def description(self) -> str:
        return "Tools for managing customers, notes, and interactions in the database."
    
    def get_tools(self) -> List[ToolDefinition]:
        """Define all customer-related tools."""
        return [
            ToolDefinition(
                name="search_customers",
                description="Search for customers by name, email, company, or status. Returns matching customers.",
                parameters={
                    "query": {"type": "string", "description": "Search query to match against name, email, or company"},
                    "status": {"type": "string", "enum": ["active", "inactive", "prospect", "churned"], "description": "Filter by customer status"},
                    "limit": {"type": "integer", "description": "Maximum number of results (default: 10)"}
                },
                required_params=[]
            ),
            ToolDefinition(
                name="get_customer_details",
                description="Get detailed information about a specific customer by ID, including recent notes and interactions.",
                parameters={
                    "customer_id": {"type": "integer", "description": "The ID of the customer to retrieve"}
                },
                required_params=["customer_id"]
            ),
            ToolDefinition(
                name="create_customer",
                description="Create a new customer in the database.",
                parameters={
                    "name": {"type": "string", "description": "Customer's full name"},
                    "email": {"type": "string", "description": "Customer's email address"},
                    "phone": {"type": "string", "description": "Customer's phone number"},
                    "company": {"type": "string", "description": "Customer's company name"},
                    "status": {"type": "string", "enum": ["active", "inactive", "prospect", "churned"], "description": "Customer status (default: prospect)"}
                },
                required_params=["name", "email"]
            ),
            ToolDefinition(
                name="update_customer",
                description="Update an existing customer's information.",
                parameters={
                    "customer_id": {"type": "integer", "description": "The ID of the customer to update"},
                    "name": {"type": "string", "description": "New customer name"},
                    "email": {"type": "string", "description": "New email address"},
                    "phone": {"type": "string", "description": "New phone number"},
                    "company": {"type": "string", "description": "New company name"},
                    "status": {"type": "string", "enum": ["active", "inactive", "prospect", "churned"], "description": "New customer status"},
                    "total_revenue": {"type": "number", "description": "Total revenue from customer"}
                },
                required_params=["customer_id"]
            ),
            ToolDefinition(
                name="get_customer_notes",
                description="Get all notes associated with a specific customer.",
                parameters={
                    "customer_id": {"type": "integer", "description": "The ID of the customer"}
                },
                required_params=["customer_id"]
            ),
            ToolDefinition(
                name="add_customer_note",
                description="Add a new note to a customer's profile.",
                parameters={
                    "customer_id": {"type": "integer", "description": "The ID of the customer"},
                    "title": {"type": "string", "description": "Title of the note"},
                    "content": {"type": "string", "description": "Content of the note"}
                },
                required_params=["customer_id", "title", "content"]
            ),
            ToolDefinition(
                name="get_customer_interactions",
                description="Get all interactions (calls, emails, meetings) with a specific customer.",
                parameters={
                    "customer_id": {"type": "integer", "description": "The ID of the customer"},
                    "interaction_type": {"type": "string", "enum": ["email", "call", "meeting", "chat", "support"], "description": "Filter by interaction type"}
                },
                required_params=["customer_id"]
            ),
            ToolDefinition(
                name="add_customer_interaction",
                description="Record a new interaction (call, email, meeting) with a customer.",
                parameters={
                    "customer_id": {"type": "integer", "description": "The ID of the customer"},
                    "interaction_type": {"type": "string", "enum": ["email", "call", "meeting", "chat", "support"], "description": "Type of interaction"},
                    "subject": {"type": "string", "description": "Subject or title of the interaction"},
                    "description": {"type": "string", "description": "Detailed description of the interaction"},
                    "outcome": {"type": "string", "description": "Outcome or result of the interaction"}
                },
                required_params=["customer_id", "interaction_type"]
            ),
            ToolDefinition(
                name="get_customer_stats",
                description="Get statistics about all customers including counts by status and total revenue.",
                parameters={},
                required_params=[]
            ),
            ToolDefinition(
                name="list_all_customers",
                description="List all customers in the database with optional pagination.",
                parameters={
                    "limit": {"type": "integer", "description": "Maximum number of customers to return (default: 50)"},
                    "offset": {"type": "integer", "description": "Number of customers to skip (default: 0)"}
                },
                required_params=[]
            )
        ]
    
    async def execute(self, function_name: str, **kwargs) -> ToolResult:
        """Execute a customer tool function."""
        try:
            if function_name == "search_customers":
                return await self._search_customers(**kwargs)
            elif function_name == "get_customer_details":
                return await self._get_customer_details(**kwargs)
            elif function_name == "create_customer":
                return await self._create_customer(**kwargs)
            elif function_name == "update_customer":
                return await self._update_customer(**kwargs)
            elif function_name == "get_customer_notes":
                return await self._get_customer_notes(**kwargs)
            elif function_name == "add_customer_note":
                return await self._add_customer_note(**kwargs)
            elif function_name == "get_customer_interactions":
                return await self._get_customer_interactions(**kwargs)
            elif function_name == "add_customer_interaction":
                return await self._add_customer_interaction(**kwargs)
            elif function_name == "get_customer_stats":
                return await self._get_customer_stats()
            elif function_name == "list_all_customers":
                return await self._list_all_customers(**kwargs)
            else:
                return ToolResult(status=ToolStatus.ERROR, message=f"Unknown function: {function_name}")
        except Exception as e:
            return ToolResult(status=ToolStatus.ERROR, message=str(e))
    
    async def _search_customers(self, query: str = None, status: str = None, limit: int = 10) -> ToolResult:
        """Search for customers."""
        db = SessionLocal()
        try:
            q = db.query(Customer)
            
            if query:
                search = f"%{query}%"
                q = q.filter(
                    or_(
                        Customer.name.ilike(search),
                        Customer.email.ilike(search),
                        Customer.company.ilike(search)
                    )
                )
            
            if status:
                q = q.filter(Customer.status == status)
            
            customers = q.limit(limit).all()
            
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data=[c.to_dict() for c in customers],
                message=f"Found {len(customers)} customer(s)"
            )
        except Exception as e:
            return ToolResult(status=ToolStatus.ERROR, message=f"Error searching customers: {str(e)}")
        finally:
            db.close()
    
    async def _get_customer_details(self, customer_id: int) -> ToolResult:
        """Get detailed customer information."""
        db = SessionLocal()
        try:
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            
            if not customer:
                return ToolResult(status=ToolStatus.ERROR, message=f"Customer with ID {customer_id} not found")
            
            data = customer.to_dict()
            data["notes"] = [n.to_dict() for n in customer.notes[-5:]]
            data["interactions"] = [i.to_dict() for i in customer.interactions[-5:]]
            
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data=data,
                message=f"Retrieved details for customer: {customer.name}"
            )
        except Exception as e:
            return ToolResult(status=ToolStatus.ERROR, message=f"Error retrieving customer: {str(e)}")
        finally:
            db.close()
    
    async def _create_customer(self, name: str, email: str, phone: str = None,
                               company: str = None, status: str = "prospect") -> ToolResult:
        """Create a new customer."""
        db = SessionLocal()
        try:
            existing = db.query(Customer).filter(Customer.email == email).first()
            if existing:
                return ToolResult(status=ToolStatus.ERROR, message=f"A customer with email {email} already exists")
            
            customer = Customer(name=name, email=email, phone=phone, company=company, status=status)
            db.add(customer)
            db.commit()
            db.refresh(customer)
            
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data=customer.to_dict(),
                message=f"Successfully created customer: {customer.name}"
            )
        except Exception as e:
            db.rollback()
            return ToolResult(status=ToolStatus.ERROR, message=f"Error creating customer: {str(e)}")
        finally:
            db.close()
    
    async def _update_customer(self, customer_id: int, **kwargs) -> ToolResult:
        """Update an existing customer."""
        db = SessionLocal()
        try:
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            
            if not customer:
                return ToolResult(status=ToolStatus.ERROR, message=f"Customer with ID {customer_id} not found")
            
            for field in ["name", "email", "phone", "company", "status", "total_revenue"]:
                if field in kwargs and kwargs[field] is not None:
                    setattr(customer, field, kwargs[field])
            
            db.commit()
            db.refresh(customer)
            
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data=customer.to_dict(),
                message=f"Successfully updated customer: {customer.name}"
            )
        except Exception as e:
            db.rollback()
            return ToolResult(status=ToolStatus.ERROR, message=f"Error updating customer: {str(e)}")
        finally:
            db.close()
    
    async def _get_customer_notes(self, customer_id: int) -> ToolResult:
        """Get notes for a customer."""
        db = SessionLocal()
        try:
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                return ToolResult(status=ToolStatus.ERROR, message=f"Customer with ID {customer_id} not found")
            
            notes = db.query(Note).filter(Note.customer_id == customer_id).all()
            
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data=[n.to_dict() for n in notes],
                message=f"Found {len(notes)} note(s) for {customer.name}"
            )
        except Exception as e:
            return ToolResult(status=ToolStatus.ERROR, message=f"Error retrieving notes: {str(e)}")
        finally:
            db.close()
    
    async def _add_customer_note(self, customer_id: int, title: str, content: str) -> ToolResult:
        """Add a note to a customer."""
        db = SessionLocal()
        try:
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                return ToolResult(status=ToolStatus.ERROR, message=f"Customer with ID {customer_id} not found")
            
            note = Note(customer_id=customer_id, title=title, content=content)
            db.add(note)
            db.commit()
            db.refresh(note)
            
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data=note.to_dict(),
                message=f"Successfully added note to {customer.name}'s profile"
            )
        except Exception as e:
            db.rollback()
            return ToolResult(status=ToolStatus.ERROR, message=f"Error adding note: {str(e)}")
        finally:
            db.close()
    
    async def _get_customer_interactions(self, customer_id: int, interaction_type: str = None) -> ToolResult:
        """Get interactions for a customer."""
        db = SessionLocal()
        try:
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                return ToolResult(status=ToolStatus.ERROR, message=f"Customer with ID {customer_id} not found")
            
            q = db.query(Interaction).filter(Interaction.customer_id == customer_id)
            if interaction_type:
                q = q.filter(Interaction.interaction_type == interaction_type)
            
            interactions = q.all()
            
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data=[i.to_dict() for i in interactions],
                message=f"Found {len(interactions)} interaction(s) with {customer.name}"
            )
        except Exception as e:
            return ToolResult(status=ToolStatus.ERROR, message=f"Error retrieving interactions: {str(e)}")
        finally:
            db.close()
    
    async def _add_customer_interaction(self, customer_id: int, interaction_type: str,
                                        subject: str = None, description: str = None, 
                                        outcome: str = None) -> ToolResult:
        """Add an interaction with a customer."""
        db = SessionLocal()
        try:
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                return ToolResult(status=ToolStatus.ERROR, message=f"Customer with ID {customer_id} not found")
            
            interaction = Interaction(
                customer_id=customer_id,
                interaction_type=interaction_type,
                subject=subject,
                description=description,
                outcome=outcome
            )
            db.add(interaction)
            db.commit()
            db.refresh(interaction)
            
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data=interaction.to_dict(),
                message=f"Successfully recorded {interaction_type} with {customer.name}"
            )
        except Exception as e:
            db.rollback()
            return ToolResult(status=ToolStatus.ERROR, message=f"Error adding interaction: {str(e)}")
        finally:
            db.close()
    
    async def _get_customer_stats(self) -> ToolResult:
        """Get customer statistics."""
        db = SessionLocal()
        try:
            total_customers = db.query(Customer).count()
            
            status_counts = {}
            for status in ["active", "inactive", "prospect", "churned"]:
                count = db.query(Customer).filter(Customer.status == status).count()
                status_counts[status] = count
            
            total_revenue = db.query(func.sum(Customer.total_revenue)).scalar() or 0
            total_interactions = db.query(Interaction).count()
            total_notes = db.query(Note).count()
            
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data={
                    "total_customers": total_customers,
                    "status_breakdown": status_counts,
                    "total_revenue": float(total_revenue),
                    "total_interactions": total_interactions,
                    "total_notes": total_notes
                },
                message="Successfully retrieved customer statistics"
            )
        except Exception as e:
            return ToolResult(status=ToolStatus.ERROR, message=f"Error retrieving statistics: {str(e)}")
        finally:
            db.close()
    
    async def _list_all_customers(self, limit: int = 50, offset: int = 0) -> ToolResult:
        """List all customers with pagination."""
        db = SessionLocal()
        try:
            customers = db.query(Customer).offset(offset).limit(limit).all()
            total = db.query(Customer).count()
            
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data={
                    "customers": [c.to_dict() for c in customers],
                    "total": total,
                    "limit": limit,
                    "offset": offset
                },
                message=f"Retrieved {len(customers)} of {total} customers"
            )
        except Exception as e:
            return ToolResult(status=ToolStatus.ERROR, message=f"Error listing customers: {str(e)}")
        finally:
            db.close()
