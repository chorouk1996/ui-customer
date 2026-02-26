"""Customers router - REST API endpoints for direct customer management."""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from typing import Optional, List
from sqlalchemy.orm import Session

from database import get_db, Customer, Note, Interaction

router = APIRouter(prefix="/api/customers", tags=["customers"])


# Pydantic models for request/response
class CustomerCreate(BaseModel):
    """Model for creating a customer."""
    name: str
    email: EmailStr
    phone: Optional[str] = None
    company: Optional[str] = None
    status: Optional[str] = "prospect"


class CustomerUpdate(BaseModel):
    """Model for updating a customer."""
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    company: Optional[str] = None
    status: Optional[str] = None
    total_revenue: Optional[float] = None


class CustomerResponse(BaseModel):
    """Response model for a customer."""
    id: int
    name: str
    email: str
    phone: Optional[str]
    company: Optional[str]
    status: str
    total_revenue: float
    created_at: Optional[str]
    updated_at: Optional[str]

    class Config:
        from_attributes = True


class NoteCreate(BaseModel):
    """Model for creating a note."""
    title: str
    content: str


class NoteResponse(BaseModel):
    """Response model for a note."""
    id: int
    customer_id: int
    title: str
    content: str
    created_at: Optional[str]
    updated_at: Optional[str]

    class Config:
        from_attributes = True


class InteractionCreate(BaseModel):
    """Model for creating an interaction."""
    interaction_type: str
    subject: Optional[str] = None
    description: Optional[str] = None
    outcome: Optional[str] = None


class InteractionResponse(BaseModel):
    """Response model for an interaction."""
    id: int
    customer_id: int
    interaction_type: str
    subject: Optional[str]
    description: Optional[str]
    outcome: Optional[str]
    created_at: Optional[str]

    class Config:
        from_attributes = True


# Customer endpoints
@router.get("/", response_model=List[CustomerResponse])
async def list_customers(
    skip: int = 0, 
    limit: int = 100,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """List all customers with optional filtering."""
    query = db.query(Customer)
    if status:
        query = query.filter(Customer.status == status)
    customers = query.offset(skip).limit(limit).all()
    return [CustomerResponse(**c.to_dict()) for c in customers]


@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """Get a specific customer by ID."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return CustomerResponse(**customer.to_dict())


@router.post("/", response_model=CustomerResponse)
async def create_customer(customer: CustomerCreate, db: Session = Depends(get_db)):
    """Create a new customer."""
    # Check if email exists
    existing = db.query(Customer).filter(Customer.email == customer.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    db_customer = Customer(**customer.model_dump())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return CustomerResponse(**db_customer.to_dict())


@router.put("/{customer_id}", response_model=CustomerResponse)
async def update_customer(
    customer_id: int, 
    customer: CustomerUpdate, 
    db: Session = Depends(get_db)
):
    """Update a customer."""
    db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    update_data = customer.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_customer, field, value)
    
    db.commit()
    db.refresh(db_customer)
    return CustomerResponse(**db_customer.to_dict())


@router.delete("/{customer_id}")
async def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    """Delete a customer."""
    db_customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not db_customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    db.delete(db_customer)
    db.commit()
    return {"message": "Customer deleted successfully"}


# Notes endpoints
@router.get("/{customer_id}/notes", response_model=List[NoteResponse])
async def get_customer_notes(customer_id: int, db: Session = Depends(get_db)):
    """Get all notes for a customer."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    notes = db.query(Note).filter(Note.customer_id == customer_id).all()
    return [NoteResponse(**n.to_dict()) for n in notes]


@router.post("/{customer_id}/notes", response_model=NoteResponse)
async def create_customer_note(
    customer_id: int, 
    note: NoteCreate, 
    db: Session = Depends(get_db)
):
    """Create a new note for a customer."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    db_note = Note(customer_id=customer_id, **note.model_dump())
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return NoteResponse(**db_note.to_dict())


# Interactions endpoints
@router.get("/{customer_id}/interactions", response_model=List[InteractionResponse])
async def get_customer_interactions(customer_id: int, db: Session = Depends(get_db)):
    """Get all interactions for a customer."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    interactions = db.query(Interaction).filter(Interaction.customer_id == customer_id).all()
    return [InteractionResponse(**i.to_dict()) for i in interactions]


@router.post("/{customer_id}/interactions", response_model=InteractionResponse)
async def create_customer_interaction(
    customer_id: int, 
    interaction: InteractionCreate, 
    db: Session = Depends(get_db)
):
    """Create a new interaction for a customer."""
    customer = db.query(Customer).filter(Customer.id == customer_id).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    db_interaction = Interaction(customer_id=customer_id, **interaction.model_dump())
    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)
    return InteractionResponse(**db_interaction.to_dict())
