@router.post("/products")
async def create_product(dto: ProductCreate, svc: ProductService = Depends(get_product_service)):
    return await svc.add_product(current_seller.id, dto)
