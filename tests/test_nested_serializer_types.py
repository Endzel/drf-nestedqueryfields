"""
Tests for filtering inside nested serializers that aren't a single
``ModelSerializer``: lists (``many=True``) and plain ``Serializer`` classes.
"""
import pytest
from rest_framework import serializers
from rest_framework.request import Request
from rest_framework.test import APIRequestFactory

from drf_nestedqueryfields import NestedQueryFieldsMixin
from tests.app.models import Continent


class ModelChild(serializers.ModelSerializer):
    class Meta:
        model = Continent
        fields = ("id", "name")


class PlainChild(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()


class ModelItem(ModelChild):
    one = ModelChild()
    many = ModelChild(many=True)

    class Meta(ModelChild.Meta):
        fields = ("id", "one", "many")


class PlainItem(serializers.Serializer):
    id = serializers.IntegerField()
    one = PlainChild()
    many = PlainChild(many=True)


class ModelParent(NestedQueryFieldsMixin, serializers.Serializer):
    id = serializers.IntegerField()
    item = ModelItem()
    items = ModelItem(many=True)


class PlainParent(NestedQueryFieldsMixin, serializers.Serializer):
    id = serializers.IntegerField()
    item = PlainItem()
    items = PlainItem(many=True)


A = {"id": 1, "name": "a"}
B = {"id": 2, "name": "b"}
ITEM = {"id": 3, "one": A, "many": [A, B]}
PARENT = {"id": 4, "item": ITEM, "items": [ITEM, ITEM]}


def get(serializer_class, query="", **kwargs):
    request = Request(APIRequestFactory().get("/?" + query))
    instance = [PARENT, PARENT] if kwargs.get("many") else PARENT
    return serializer_class(instance, context={"request": request}, **kwargs).data


@pytest.fixture(params=[ModelParent, PlainParent])
def parent(request):
    return request.param


def test_include_inside_single(parent):
    assert get(parent, "fields=item.id") == {"item": {"id": 3}}


def test_exclude_inside_single(parent):
    assert get(parent, "fields!=item.many,item.one.id,items") == {
        "id": 4,
        "item": {"id": 3, "one": {"name": "a"}},
    }


def test_include_inside_list(parent):
    assert get(parent, "fields=items.id") == {"items": [{"id": 3}, {"id": 3}]}


def test_exclude_inside_list(parent):
    expected = {"id": 3, "one": A}
    assert get(parent, "fields!=item,items.many") == {
        "id": 4,
        "items": [expected, expected],
    }


def test_include_through_list_in_list(parent):
    expected = {"many": [{"name": "a"}, {"name": "b"}]}
    assert get(parent, "fields=items.many.name") == {"items": [expected, expected]}


def test_exclude_through_list_in_list(parent):
    expected = {"id": 3, "one": A, "many": [{"id": 1}, {"id": 2}]}
    assert get(parent, "fields!=item,items.many.name") == {
        "id": 4,
        "items": [expected, expected],
    }


def test_include_and_exclude_inside_list(parent):
    assert get(parent, "fields=items&fields!=items.one,items.many") == {
        "items": [{"id": 3}, {"id": 3}]
    }


def test_naming_the_list_itself_keeps_it_whole(parent):
    assert get(parent, "fields=items") == {"items": [ITEM, ITEM]}


def test_unknown_field_inside_list(parent):
    assert get(parent, "fields=items.nope") == {"items": [{}, {}]}


def test_list_response_with_nested_list(parent):
    expected = {"items": [{"id": 3}, {"id": 3}]}
    assert get(parent, "fields=items.id", many=True) == [expected, expected]


def test_filtering_does_not_leak_into_later_requests(parent):
    get(parent, "fields=item.id,items.many.name")
    assert get(parent) == PARENT
