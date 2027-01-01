"""Pydantic request and response models for ShopCart API."""

from __future__ import annotations

from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    email: str = Field(..., min_length=5, max_length=120)
    full_name: str = Field(..., min_length=2, max_length=80)
    password: str = Field(..., min_length=6, max_length=128)


class LoginRequest(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class ProductResponse(BaseModel):
    id: int
    name: str
    category: str
    price: float
    stock: int
    description: str
    low_stock: bool = False


class CartAddRequest(BaseModel):
    product_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0, le=100)


class CartUpdateRequest(BaseModel):
    quantity: int = Field(..., ge=0, le=100)


class CartItemResponse(BaseModel):
    product_id: int
    name: str
    unit_price: float
    quantity: int
    line_total: float
    available_stock: int


class CartResponse(BaseModel):
    items: list[CartItemResponse]
    item_count: int
    subtotal: float


class CheckoutRequest(BaseModel):
    promo_code: str | None = None
    region: str = "EU"


class OrderItemResponse(BaseModel):
    product_id: int
    product_name: str
    unit_price: float
    quantity: int
    line_total: float


class OrderResponse(BaseModel):
    id: int
    subtotal: float
    discount: float
    shipping: float
    tax: float
    total: float
    promo_code: str | None
    region: str
    status: str
    created_at: str
    items: list[OrderItemResponse]
