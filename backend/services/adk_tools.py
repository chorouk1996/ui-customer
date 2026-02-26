"""ADK-style tools for customer database operations."""
from typing import Any, Dict, List, Optional
from sqlalchemy import or_, func

from database.models import Customer, Note, Interaction
from database.connection import SessionLocal


def search_customers(query: str = None, status: str = None, limit: int = 10) -> dict:
    """
    Search for customers in the database by name, email, company, or status.
    
    Args:
        query: Search query to match against name, email, or company
        status: Filter by customer status (active, inactive, prospect, churned)
        limit: Maximum number of results to return (default: 10)
    
    Returns:
        Dictionary with found customers and count
    """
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
        
        return {
            "success": True,
            "data": [c.to_dict() for c in customers],
            "message": f"Found {len(customers)} customer(s)"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def get_customer_details(customer_id: int) -> dict:
    """
    Get detailed information about a specific customer by ID.
    
    Args:
        customer_id: The ID of the customer to retrieve
    
    Returns:
        Customer details including recent notes and interactions
    """
    db = SessionLocal()
    try:
        customer = db.query(Customer).filter(Customer.id == cd ..).first()
        
        if not customer:
            return {"success": False, "error": f"Customer with ID {customer_id} not found"}
        
        data = customer.to_dict()
        data["notes"] = [n.to_dict() for n in customer.notes[-5:]]
        data["interactions"] = [i.to_dict() for i in customer.interactions[-5:]]
        
        return {
            "success": True,
            "data": data,
            "message": f"Retrieved details for customer: {customer.name}"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def create_customer(name: str, email: str, phone: str = None, 
                   company: str = None, status: str = "prospect") -> dict:
    """
    Create a new customer in the database.
    
    Args:
        name: Customer's full name
        email: Customer's email address
        phone: Customer's phone number (optional)
        company: Customer's company name (optional)
        status: Customer status - active, inactive, prospect, or churned (default: prospect)
    
    Returns:
        The created customer data
    """
    db = SessionLocal()
    try:
        existing = db.query(Customer).filter(Customer.email == email).first()
        if existing:
            return {"success": False, "error": f"A customer with email {email} already exists"}
        
        customer = Customer(name=name, email=email, phone=phone, company=company, status=status)
        db.add(customer)
        db.commit()
        db.refresh(customer)
        
        return {
            "success": True,
            "data": customer.to_dict(),
            "message": f"Successfully created customer: {customer.name}"
        }
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def update_customer(customer_id: int, name: str = None, email: str = None,
                   phone: str = None, company: str = None, status: str = None,
                   total_revenue: float = None) -> dict:
    """
    Update an existing customer's information.
    
    Args:
        customer_id: The ID of the customer to update
        name: New customer name (optional)
        email: New email address (optional)
        phone: New phone number (optional)
        company: New company name (optional)
        status: New customer status (optional)
        total_revenue: Total revenue from customer (optional)
    
    Returns:
        The updated customer data
    """
    db = SessionLocal()
    try:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        
        if not customer:
            return {"success": False, "error": f"Customer with ID {customer_id} not found"}
        
        if name is not None:
            customer.name = name
        if email is not None:
            customer.email = email
        if phone is not None:
            customer.phone = phone
        if company is not None:
            customer.company = company
        if status is not None:
            customer.status = status
        if total_revenue is not None:
            customer.total_revenue = total_revenue
        
        db.commit()
        db.refresh(customer)
        
        return {
            "success": True,
            "data": customer.to_dict(),
            "message": f"Successfully updated customer: {customer.name}"
        }
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def get_customer_notes(customer_id: int) -> dict:
    """
    Get all notes associated with a specific customer.
    
    Args:
        customer_id: The ID of the customer
    
    Returns:
        List of notes for the customer
    """
    db = SessionLocal()
    try:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return {"success": False, "error": f"Customer with ID {customer_id} not found"}
        
        notes = db.query(Note).filter(Note.customer_id == customer_id).all()
        
        return {
            "success": True,
            "data": [n.to_dict() for n in notes],
            "message": f"Found {len(notes)} note(s) for {customer.name}"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def add_customer_note(customer_id: int, title: str, content: str) -> dict:
    """
    Add a new note to a customer's profile.
    
    Args:
        customer_id: The ID of the customer
        title: Title of the note
        content: Content of the note
    
    Returns:
        The created note data
    """
    db = SessionLocal()
    try:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return {"success": False, "error": f"Customer with ID {customer_id} not found"}
        
        note = Note(customer_id=customer_id, title=title, content=content)
        db.add(note)
        db.commit()
        db.refresh(note)
        
        return {
            "success": True,
            "data": note.to_dict(),
            "message": f"Successfully added note to {customer.name}'s profile"
        }
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def get_customer_interactions(customer_id: int, interaction_type: str = None) -> dict:
    """
    Get all interactions (calls, emails, meetings) with a specific customer.
    
    Args:
        customer_id: The ID of the customer
        interaction_type: Filter by type (email, call, meeting, chat, support)
    
    Returns:
        List of interactions with the customer
    """
    db = SessionLocal()
    try:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return {"success": False, "error": f"Customer with ID {customer_id} not found"}
        
        q = db.query(Interaction).filter(Interaction.customer_id == customer_id)
        if interaction_type:
            q = q.filter(Interaction.interaction_type == interaction_type)
        
        interactions = q.all()
        
        return {
            "success": True,
            "data": [i.to_dict() for i in interactions],
            "message": f"Found {len(interactions)} interaction(s) with {customer.name}"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def add_customer_interaction(customer_id: int, interaction_type: str,
                            subject: str = None, description: str = None, 
                            outcome: str = None) -> dict:
    """
    Record a new interaction (call, email, meeting) with a customer.
    
    Args:
        customer_id: The ID of the customer
        interaction_type: Type of interaction (email, call, meeting, chat, support)
        subject: Subject or title of the interaction (optional)
        description: Detailed description of the interaction (optional)
        outcome: Outcome or result of the interaction (optional)
    
    Returns:
        The created interaction data
    """
    db = SessionLocal()
    try:
        customer = db.query(Customer).filter(Customer.id == customer_id).first()
        if not customer:
            return {"success": False, "error": f"Customer with ID {customer_id} not found"}
        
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
        
        return {
            "success": True,
            "data": interaction.to_dict(),
            "message": f"Successfully recorded {interaction_type} with {customer.name}"
        }
    except Exception as e:
        db.rollback()
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def get_customer_stats() -> dict:
    """
    Get statistics about all customers including counts by status and total revenue.
    
    Returns:
        Customer statistics summary
    """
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
        
        return {
            "success": True,
            "data": {
                "total_customers": total_customers,
                "status_breakdown": status_counts,
                "total_revenue": float(total_revenue),
                "total_interactions": total_interactions,
                "total_notes": total_notes
            },
            "message": "Successfully retrieved customer statistics"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


def list_all_customers(limit: int = 50, offset: int = 0) -> dict:
    """
    List all customers in the database with optional pagination.
    
    Args:
        limit: Maximum number of customers to return (default: 50)
        offset: Number of customers to skip (default: 0)
    
    Returns:
        List of customers with pagination info
    """
    db = SessionLocal()
    try:
        customers = db.query(Customer).offset(offset).limit(limit).all()
        total = db.query(Customer).count()
        
        return {
            "success": True,
            "data": {
                "customers": [c.to_dict() for c in customers],
                "total": total,
                "limit": limit,
                "offset": offset
            },
            "message": f"Retrieved {len(customers)} of {total} customers"
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        db.close()


# List of all tool functions for ADK
ALL_TOOLS = [
    search_customers,
    get_customer_details,
    create_customer,
    update_customer,
    get_customer_notes,
    add_customer_note,
    get_customer_interactions,
    add_customer_interaction,
    get_customer_stats,
    list_all_customers,
]
