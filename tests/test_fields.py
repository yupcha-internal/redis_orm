"""Tests for Field and Comparison classes."""
import pytest
from redisearch_orm import Field
from redisearch_orm.fields import Comparison, LogicalExpression


def test_field_default():
    """Test Field with default value."""
    field = Field(default="test")
    assert field.default == "test"
    assert field.index == False


def test_field_indexed():
    """Test Field with index=True."""
    field = Field(index=True)
    assert field.index == True


def test_field_equality_comparison():
    """Test Field == operator."""
    field = Field()
    field.name = "username"
    
    comparison = field == "john"
    assert isinstance(comparison, Comparison)
    assert comparison.field == "username"
    assert comparison.operator == "=="
    assert comparison.value == "john"


def test_field_logical_and():
    """Test Field with & operator."""
    field1 = Field()
    field1.name = "age"
    field2 = Field()
    field2.name = "active"
    
    expr = (field1 > 18) & (field2 == True)
    assert isinstance(expr, LogicalExpression)
    assert expr.operator == "AND"


def test_field_logical_or():
    """Test Field with | operator."""
    field1 = Field()
    field1.name = "role"
    field2 = Field()
    field2.name = "role"
    
    expr = (field1 == "admin") | (field2 == "moderator")
    assert isinstance(expr, LogicalExpression)
    assert expr.operator == "OR"


def test_comparison_operators():
    """Test all comparison operators."""
    field = Field()
    field.name = "score"
    
    assert (field == 100).operator == "=="
    assert (field != 100).operator == "!="
    assert (field < 100).operator == "<"
    assert (field <= 100).operator == "<="
    assert (field > 100).operator == ">"
    assert (field >= 100).operator == ">="
