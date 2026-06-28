from georeasonbench.generator.primitives import Line, Point, Polygon, Triangle, are_parallel, are_perpendicular


def test_distance_and_triangle_area():
    a = Point("A", 0, 0)
    b = Point("B", 3, 0)
    c = Point("C", 0, 4)
    triangle = Triangle("ABC", a, b, c)
    assert a.distance_to(b) == 3
    assert triangle.area() == 6
    assert round(triangle.angles()["A"], 4) == 90


def test_polygon_area_and_relationships():
    polygon = Polygon("rect", [Point("A", 0, 0), Point("B", 4, 0), Point("C", 4, 2), Point("D", 0, 2)])
    assert polygon.area() == 8
    assert are_parallel(Line("ab", Point("A", 0, 0), Point("B", 2, 0)), Line("cd", Point("C", 0, 1), Point("D", 2, 1)))
    assert are_perpendicular(Line("x", Point("A", 0, 0), Point("B", 2, 0)), Line("y", Point("C", 0, 0), Point("D", 0, 2)))
