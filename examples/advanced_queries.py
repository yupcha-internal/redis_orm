"""
Advanced queries example for redis_orm package.
Demonstrates complex queries with comparisons and logical operators.
"""
import redis
from redisearch_orm import RedisORM, Field, Migrator


# Configure Redis connection
redis_client = redis.Redis(
    host='localhost',
    port=6379,
    decode_responses=True
)


# Define models
class Product(RedisORM):
    name: str = Field(index=True, default="")
    price: float = Field(index=True, default=0.0)
    stock: int = Field(index=True, default=0)
    category: str = Field(index=True, default="")
    
    class Meta:
        database = redis_client


# Run migrations
Migrator().run()


def setup_sample_data():
    """Create sample products."""
    products = [
        Product(name="Laptop", price=999.99, stock=50, category="Electronics"),
        Product(name="Mouse", price=29.99, stock=200, category="Electronics"),
        Product(name="Keyboard", price=79.99, stock=150, category="Electronics"),
        Product(name="Desk", price=299.99, stock=30, category="Furniture"),
        Product(name="Chair", price=199.99, stock=45, category="Furniture"),
    ]
    
    for i, product in enumerate(products, 1):
        product.pk = f"product:{i}"
        product.save()
    
    print("✅ Created 5 sample products\n")


def query_by_equality():
    """Find products by exact category."""
    print("=== Query by Equality (category == 'Electronics') ===")
    results = Product.find(category="Electronics").all()
    for product in results:
        print(f"  {product.name}: ${product.price}")
    print()


def query_by_comparison():
    """Find products with price > 100."""
    print("=== Query by Comparison (price > 100) ===")
    results = Product.find(Product.price > 100).all()
    for product in results:
        print(f"  {product.name}: ${product.price}")
    print()


def query_with_and():
    """Find electronics with price < 100."""
    print("=== Query with AND (category == 'Electronics' AND price < 100) ===")
    results = Product.find(
        (Product.category == "Electronics") & (Product.price < 100)
    ).all()
    for product in results:
        print(f"  {product.name}: ${product.price}")
    print()


def query_with_or():
    """Find products that are either expensive OR low stock."""
    print("=== Query with OR (price > 250 OR stock < 50) ===")
    results = Product.find(
        (Product.price > 250) | (Product.stock < 50)
    ).all()
    for product in results:
        print(f"  {product.name}: ${product.price}, Stock: {product.stock}")
    print()


def query_with_range():
    """Find products in price range 50-200."""
    print("=== Query with Range (50 <= price <= 200) ===")
    results = Product.find(
        (Product.price >= 50) & (Product.price <= 200)
    ).all()
    for product in results:
        print(f"  {product.name}: ${product.price}")
    print()


def query_with_limit():
    """Get first 2 electronics."""
    print("=== Query with Limit (limit to 2 results) ===")
    results = Product.find(category="Electronics").limit(2).all()
    for product in results:
        print(f"  {product.name}: ${product.price}")
    print()


def query_first():
    """Get the first product in Furniture category."""
    print("=== Query First (first furniture item) ===")
    product = Product.find(category="Furniture").first()
    if product:
        print(f"  {product.name}: ${product.price}")
    print()


def query_count():
    """Count products by category."""
    print("=== Query Count ===")
    electronics_query = Product.find(category="Electronics")
    electronics_query.all()  # Execute query first
    print(f"  Electronics count: {electronics_query.count()}")
    
    furniture_query = Product.find(category="Furniture")
    furniture_query.all()  # Execute query first
    print(f"  Furniture count: {furniture_query.count()}")
    print()


def complex_query():
    """Complex query combining multiple conditions."""
    print("=== Complex Query ===")
    print("(category == 'Electronics' AND price < 100) OR (category == 'Furniture' AND stock > 40)")
    results = Product.find(
        ((Product.category == "Electronics") & (Product.price < 100)) |
        ((Product.category == "Furniture") & (Product.stock > 40))
    ).all()
    for product in results:
        print(f"  {product.name}: ${product.price}, Stock: {product.stock}, Category: {product.category}")
    print()


if __name__ == "__main__":
    print("=== Redis ORM Advanced Queries ===\n")
    
    setup_sample_data()
    
    query_by_equality()
    query_by_comparison()
    query_with_and()
    query_with_or()
    query_with_range()
    query_with_limit()
    query_first()
    query_count()
    complex_query()
    
    print("=== Demo Complete ===")
