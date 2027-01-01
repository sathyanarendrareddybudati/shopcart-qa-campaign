"""FastAPI application entrypoint for ShopCart."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.auth import create_token, decode_token, hash_password, verify_password
from app.database import get_connection, init_db
from app.models import (
    AuthResponse,
    CartAddRequest,
    CartResponse,
    CartUpdateRequest,
    CheckoutRequest,
    LoginRequest,
    OrderResponse,
    ProductResponse,
    RegisterRequest,
    UserResponse,
)
from app.services.cart import (
    CartError,
    add_to_cart,
    get_cart,
    remove_from_cart,
    update_cart_item,
)
from app.services.catalog import get_product, list_products
from app.services.orders import checkout_cart, get_order_by_id, list_orders
from app.services.pricing import PricingError

STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(title="ShopCart API", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


def get_current_user(authorization: str | None = Header(default=None)) -> dict:
    """Authenticate Bearer token and return current user record."""
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Authentication required.")
    token = authorization.split(" ", 1)[1].strip()
    payload = decode_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token.")
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, email, full_name FROM users WHERE id = ?",
            (payload["sub"],),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=401, detail="User not found.")
    return {"id": int(row["id"]), "email": row["email"], "full_name": row["full_name"]}


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "shopcart"}


@app.post("/api/auth/register", response_model=AuthResponse, status_code=201)
def register(req: RegisterRequest) -> AuthResponse:
    email = req.email.strip().lower()
    if "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(status_code=422, detail="Invalid email format.")
    with get_connection() as conn:
        existing = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing is not None:
            raise HTTPException(status_code=409, detail="Email is already registered.")
        pw_hash = hash_password(req.password)
        cur = conn.execute(
            "INSERT INTO users (email, full_name, password_hash) VALUES (?, ?, ?)",
            (email, req.full_name.strip(), pw_hash),
        )
        user_id = int(cur.lastrowid)
    token = create_token(user_id, email)
    return AuthResponse(
        access_token=token,
        user=UserResponse(id=user_id, email=email, full_name=req.full_name.strip()),
    )


@app.post("/api/auth/login", response_model=AuthResponse)
def login(req: LoginRequest) -> AuthResponse:
    email = req.email.strip().lower()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT id, email, full_name, password_hash FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    if row is None or not verify_password(req.password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password.")
    user_id = int(row["id"])
    token = create_token(user_id, row["email"])
    return AuthResponse(
        access_token=token,
        user=UserResponse(id=user_id, email=row["email"], full_name=row["full_name"]),
    )


@app.get("/api/auth/me", response_model=UserResponse)
def me(user: dict = Depends(get_current_user)) -> UserResponse:
    return UserResponse(**user)


@app.get("/api/products", response_model=list[ProductResponse])
def products(
    q: str | None = Query(default=None),
    category: str | None = Query(default=None),
    max_price: float | None = Query(default=None, ge=0),
) -> list[ProductResponse]:
    with get_connection() as conn:
        rows = list_products(conn, q=q, category=category, max_price=max_price)
    return [ProductResponse(**r) for r in rows]


@app.get("/api/products/{product_id}", response_model=ProductResponse)
def product_detail(product_id: int) -> ProductResponse:
    with get_connection() as conn:
        product = get_product(conn, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found.")
    return ProductResponse(**product)


@app.get("/api/cart", response_model=CartResponse)
def view_cart(user: dict = Depends(get_current_user)) -> CartResponse:
    with get_connection() as conn:
        return CartResponse(**get_cart(conn, user["id"]))


@app.post("/api/cart/items", response_model=CartResponse)
def add_item(req: CartAddRequest, user: dict = Depends(get_current_user)) -> CartResponse:
    with get_connection() as conn:
        try:
            return CartResponse(**add_to_cart(conn, user["id"], req.product_id, req.quantity))
        except CartError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.put("/api/cart/items/{product_id}", response_model=CartResponse)
def update_item(
    product_id: int,
    req: CartUpdateRequest,
    user: dict = Depends(get_current_user),
) -> CartResponse:
    with get_connection() as conn:
        try:
            return CartResponse(**update_cart_item(conn, user["id"], product_id, req.quantity))
        except CartError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.delete("/api/cart/items/{product_id}", response_model=CartResponse)
def delete_item(product_id: int, user: dict = Depends(get_current_user)) -> CartResponse:
    with get_connection() as conn:
        try:
            return CartResponse(**remove_from_cart(conn, user["id"], product_id))
        except CartError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc


@app.post("/api/orders/checkout", response_model=OrderResponse, status_code=201)
def checkout(req: CheckoutRequest, user: dict = Depends(get_current_user)) -> OrderResponse:
    with get_connection() as conn:
        try:
            order = checkout_cart(
                conn,
                user_id=user["id"],
                promo_code=req.promo_code,
                region=req.region,
            )
            return OrderResponse(**order)
        except CartError as exc:
            raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
        except PricingError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/orders", response_model=list[OrderResponse])
def orders(user: dict = Depends(get_current_user)) -> list[OrderResponse]:
    with get_connection() as conn:
        return [OrderResponse(**o) for o in list_orders(conn, user["id"])]


@app.get("/api/orders/{order_id}", response_model=OrderResponse)
def order_detail(order_id: int, user: dict = Depends(get_current_user)) -> OrderResponse:
    with get_connection() as conn:
        order = get_order_by_id(conn, user["id"], order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found.")
    return OrderResponse(**order)
