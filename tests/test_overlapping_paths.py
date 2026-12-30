"""
Tests for requests naming both a field and something nested inside it,
e.g. ``?fields=province,province.name``. The broader path must win.

Field names are collected into a set, so their order varies between processes.
These tests pass ordered lists instead, to cover every order deterministically.
"""
from itertools import permutations

import pytest

from tests.app.data import get_city_object
from tests.app.serializers import CitySerializer

OVERLAPPING = ["province", "province.name", "province.region.country.name"]


def filtered_city(include=(), exclude=()):
    serializer = CitySerializer(get_city_object(pk=1))
    serializer._apply_field_filtering(include, exclude)
    return serializer.data


@pytest.mark.parametrize("names", list(permutations(OVERLAPPING)))
def test_including_a_field_and_its_subfields_keeps_the_whole_field(names):
    unfiltered = CitySerializer(get_city_object(pk=1)).data
    assert filtered_city(include=names) == {"province": unfiltered["province"]}


@pytest.mark.parametrize("names", list(permutations(OVERLAPPING)))
def test_excluding_a_field_and_its_subfields_removes_the_whole_field(names):
    assert filtered_city(exclude=names) == {"id": 1, "name": "Ronda", "code": "RO"}


@pytest.mark.parametrize(
    "names",
    list(permutations(["province.region", "province.region.name", "province.code"])),
)
def test_overlap_below_the_first_level(names):
    unfiltered = CitySerializer(get_city_object(pk=1)).data
    assert filtered_city(include=names) == {
        "province": {"code": "MA", "region": unfiltered["province"]["region"]}
    }


def test_excluding_a_subfield_of_an_included_field():
    data = filtered_city(include=["province"], exclude=["province.region"])
    assert data == {"province": {"id": 1, "name": "Málaga", "code": "MA"}}
