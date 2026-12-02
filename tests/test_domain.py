from app.domain import Detection, summarize

FULL_ZONE = (0.0, 0.0, 1.0, 1.0)


def create_detection(
    label="carro",
    confidence=0.90,
    box=(0.1, 0.1, 0.3, 0.3)
):
    return Detection(
        label=label,
        confidence=confidence,
        box=box
    )


def test_empty_scene():
    result = summarize([], FULL_ZONE, 5)

    assert result["total"] == 0
    assert result["alert"] is False
    assert result["objects"] == []
    assert all(value == 0 for value in result["counts"].values())


def test_vehicle_count():
    detections = [
        create_detection("carro"),
        create_detection("carro"),
        create_detection("ônibus"),
        create_detection("motocicleta"),
    ]

    result = summarize(detections, FULL_ZONE, 5)

    assert result["total"] == 4
    assert result["counts"]["carro"] == 2
    assert result["counts"]["ônibus"] == 1
    assert result["counts"]["motocicleta"] == 1


def test_alert_at_limit():
    detections = [
        create_detection() for _ in range(5)
    ]

    result = summarize(detections, FULL_ZONE, 5)

    assert result["total"] == 5
    assert result["alert"] is True


def test_alert_below_limit():
    detections = [
        create_detection() for _ in range(4)
    ]

    result = summarize(detections, FULL_ZONE, 5)

    assert result["alert"] is False


def test_alert_above_limit():
    detections = [
        create_detection() for _ in range(6)
    ]

    result = summarize(detections, FULL_ZONE, 5)

    assert result["alert"] is True


def test_vehicle_outside_zone():
    zone = (0.0, 0.0, 0.5, 0.5)

    detections = [
        create_detection(
            box=(0.1, 0.1, 0.3, 0.3)
        ),
        create_detection(
            box=(0.7, 0.7, 0.9, 0.9)
        ),
    ]

    result = summarize(detections, zone, 5)

    assert result["total"] == 1
    assert result["objects"][0]["inside_zone"] is True
    assert result["objects"][1]["inside_zone"] is False


def test_all_vehicle_classes():
    labels = [
        "bicicleta",
        "carro",
        "motocicleta",
        "ônibus",
        "caminhão",
    ]

    detections = [
        create_detection(label) for label in labels
    ]

    result = summarize(detections, FULL_ZONE, 5)

    assert result["total"] == 5

    for label in labels:
        assert result["counts"][label] == 1


def test_detection_confidence():
    detection = create_detection(confidence=0.85)

    result = summarize([detection], FULL_ZONE, 5)

    assert result["objects"][0]["confidence"] == 0.85