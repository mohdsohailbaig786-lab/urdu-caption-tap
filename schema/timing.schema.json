{
  "type": "object",
  "required": [
    "format",
    "version",
    "source",
    "phrases"
  ],
  "properties": {
    "format": {
      "const": "uctjson"
    },
    "version": {
      "const": 1
    },
    "source": {
      "type": "object",
      "required": [
        "filename",
        "duration"
      ],
      "properties": {
        "filename": {
          "type": "string",
          "minLength": 1
        },
        "duration": {
          "type": "integer",
          "minimum": 1
        },
        "fingerprint": {
          "type": "string"
        }
      }
    },
    "phrases": {
      "type": "array",
      "minItems": 1,
      "items": {
        "$ref": "#/$defs/phrase"
      }
    }
  },
  "$defs": {
    "phrase": {
      "type": "object",
      "required": [
        "id",
        "urdu",
        "roman",
        "start",
        "end",
        "urduTokens"
      ],
      "properties": {
        "id": {
          "type": "string"
        },
        "urdu": {
          "type": "string"
        },
        "roman": {
          "type": "string"
        },
        "start": {
          "type": "integer",
          "minimum": 0
        },
        "end": {
          "type": "integer",
          "minimum": 1
        },
        "urduTokens": {
          "type": "array",
          "minItems": 1,
          "items": {
            "$ref": "#/$defs/token"
          }
        },
        "romanSpans": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/token"
          }
        }
      }
    },
    "token": {
      "type": "object",
      "required": [
        "id",
        "text",
        "start",
        "end",
        "provenance"
      ],
      "properties": {
        "id": {
          "type": "string"
        },
        "text": {
          "type": "string",
          "minLength": 1
        },
        "start": {
          "type": [
            "integer",
            "null"
          ],
          "minimum": 0
        },
        "end": {
          "type": [
            "integer",
            "null"
          ],
          "minimum": 0
        },
        "provenance": {
          "enum": [
            "tap",
            "estimated",
            "reviewed",
            "skipped"
          ]
        }
      },
      "if": {
        "properties": {
          "provenance": {
            "const": "skipped"
          }
        }
      },
      "then": {
        "properties": {
          "start": {
            "type": "null"
          },
          "end": {
            "type": "null"
          }
        }
      },
      "else": {
        "properties": {
          "start": {
            "type": "integer"
          },
          "end": {
            "type": "integer"
          }
        }
      }
    }
  },
  "$schema": "https://json-schema.org/draft/2020-12/schema"
}
