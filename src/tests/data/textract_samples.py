TEXTRACT_RESPONSE = {
    "Blocks": [
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["KEY"],
            "Relationships": [{"Type": "VALUE", "Ids": ["2"]}],
            "Id": "1",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["VALUE"],
            "Relationships": [{"Type": "CHILD", "Ids": ["3"]}],
            "Id": "2",
            "Geometry": {"BoundingBox": {"Top": 0.5, "Left": 0.6, "Width": 0.3, "Height": 0.2}},
        },
        {
            "BlockType": "SELECTION_ELEMENT",
            "Id": "3",
            "Geometry": {"BoundingBox": {"Top": 0.5, "Left": 0.6, "Width": 0.2, "Height": 0.3}},
        },
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["KEY"],
            "Relationships": [
                {"Type": "VALUE", "Ids": ["5"]},
                {"Type": "CHILD", "Ids": ["6"]},
            ],
            "Id": "4",
            "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
        },
        {
            "BlockType": "KEY_VALUE_SET",
            "EntityTypes": ["VALUE"],
            "Relationships": [{"Type": "CHILD", "Ids": ["7"]}],
            "Id": "5",
            "Geometry": {"BoundingBox": {"Top": 0.4, "Left": 0.3, "Width": 0.2, "Height": 0.5}},
        },
        {
            "BlockType": "WORD",
            "Confidence": 99.98129272460938,
            "Text": "AGENCY",
            "Id": "6",
        },
        {
            "BlockType": "WORD",
            "Confidence": 99.98129272460938,
            "Text": "VALUE_AGENCY",
            "Id": "7",
        },
    ]
}


ONLY_STRING_BLOCKS = [
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["KEY"],
        "Relationships": [
            {"Type": "VALUE", "Ids": ["5"]},
            {"Type": "CHILD", "Ids": ["6"]},
        ],
        "Id": "4",
        "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["VALUE"],
        "Relationships": [{"Type": "CHILD", "Ids": ["7"]}],
        "Id": "5",
        "Geometry": {"BoundingBox": {"Top": 0.4, "Left": 0.3, "Width": 0.2, "Height": 0.5}},
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "AGENCY",
        "Id": "6",
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "VALUE_AGENCY",
        "Id": "7",
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["KEY"],
        "Relationships": [
            {"Type": "VALUE", "Ids": ["8"]},
            {"Type": "CHILD", "Ids": ["9"]},
        ],
        "Id": "7",
        "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["VALUE"],
        "Relationships": [{"Type": "CHILD", "Ids": ["10"]}],
        "Id": "8",
        "Geometry": {"BoundingBox": {"Top": 0.2, "Left": 0.6, "Width": 0.4, "Height": 0.3}},
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "HELLO",
        "Id": "9",
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "VALUE_HELLO",
        "Id": "10",
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["KEY"],
        "Relationships": [
            {"Type": "VALUE", "Ids": ["12"]},
            {"Type": "CHILD", "Ids": ["13"]},
        ],
        "Id": "11",
        "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["VALUE"],
        "Relationships": [{"Type": "CHILD", "Ids": ["14"]}],
        "Id": "12",
        "Geometry": {"BoundingBox": {"Top": 0.7, "Left": 0.4, "Width": 0.2, "Height": 0.2}},
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "COOL",
        "Id": "13",
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "VALUE_COOL",
        "Id": "14",
    },
]


ONLY_CHECKMARK_BLOCKS = [
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["KEY"],
        "Relationships": [
            {"Type": "VALUE", "Ids": ["2"]},
            {"Type": "CHILD", "Ids": ["4"]},
        ],
        "Id": "1",
        "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["VALUE"],
        "Relationships": [{"Type": "CHILD", "Ids": ["3"]}],
        "Id": "2",
        "Geometry": {"BoundingBox": {"Top": 0.5, "Left": 0.6, "Width": 0.3, "Height": 0.2}},
    },
    {
        "BlockType": "SELECTION_ELEMENT",
        "Id": "3",
        "Geometry": {"BoundingBox": {"Top": 0.5, "Left": 0.6, "Width": 0.3, "Height": 0.2}},
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "CHECKMARK_KEY",
        "Id": "4",
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["KEY"],
        "Relationships": [
            {"Type": "VALUE", "Ids": ["6"]},
            {"Type": "CHILD", "Ids": ["8"]},
        ],
        "Id": "5",
        "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["VALUE"],
        "Relationships": [{"Type": "CHILD", "Ids": ["7"]}],
        "Id": "6",
        "Geometry": {"BoundingBox": {"Top": 0.4, "Left": 0.3, "Width": 0.5, "Height": 0.4}},
    },
    {
        "BlockType": "SELECTION_ELEMENT",
        "Id": "7",
        "Geometry": {"BoundingBox": {"Top": 0.4, "Left": 0.3, "Width": 0.5, "Height": 0.4}},
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "CHECKMARK_KEY_2",
        "Id": "8",
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["KEY"],
        "Relationships": [
            {"Type": "VALUE", "Ids": ["10"]},
            {"Type": "CHILD", "Ids": ["12"]},
        ],
        "Id": "9",
        "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["VALUE"],
        "Relationships": [{"Type": "CHILD", "Ids": ["11"]}],
        "Id": "10",
        "Geometry": {"BoundingBox": {"Top": 0.2, "Left": 0.1, "Width": 0.6, "Height": 0.7}},
    },
    {
        "BlockType": "SELECTION_ELEMENT",
        "Id": "11",
        "Geometry": {"BoundingBox": {"Top": 0.2, "Left": 0.1, "Width": 0.6, "Height": 0.7}},
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "CHECKMARK_KEY_3",
        "Id": "12",
    },
]


KEY_WITH_SEVERAL_CHILD_BLOCKS = [
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["KEY"],
        "Relationships": [
            {"Type": "VALUE", "Ids": ["31"]},
            {
                "Type": "CHILD",
                "Ids": [
                    "32",
                    "33",
                    "34",
                ],
            },
        ],
        "Id": "30",
        "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["VALUE"],
        "Relationships": [{"Type": "CHILD", "Ids": ["35"]}],
        "Id": "31",
        "Geometry": {"BoundingBox": {"Top": 0.4, "Left": 0.3, "Width": 0.2, "Height": 0.5}},
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "key-part-1",
        "Id": "32",
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "key-part-2",
        "Id": "33",
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "key-part-3",
        "Id": "34",
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "VALUE_AGENCY",
        "Id": "35",
    },
]


VALUE_WITH_SEVERAL_CHILD_BLOCKS = [
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["KEY"],
        "Relationships": [
            {"Type": "VALUE", "Ids": ["21"]},
            {"Type": "CHILD", "Ids": ["22"]},
        ],
        "Id": "20",
        "Geometry": {"BoundingBox": {"Top": 0.1, "Left": 0.2, "Width": 0.3, "Height": 0.4}},
    },
    {
        "BlockType": "KEY_VALUE_SET",
        "EntityTypes": ["VALUE"],
        "Relationships": [
            {
                "Type": "CHILD",
                "Ids": [
                    "23",
                    "24",
                ],
            },
        ],
        "Id": "21",
        "Geometry": {"BoundingBox": {"Top": 0.4, "Left": 0.3, "Width": 0.2, "Height": 0.5}},
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Text": "key",
        "Id": "22",
    },
    {
        "BlockType": "WORD",
        "Confidence": 99.98129272460938,
        "Id": "23",
        "Text": "value",
    },
    {
        "BlockType": "SELECTION_ELEMENT",
        "Id": "24",
    },
]
