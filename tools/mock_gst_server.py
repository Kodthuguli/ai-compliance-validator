from flask import Flask, request, jsonify
import json

app = Flask(__name__)

# Load mock vendor registry
with open("data/vendor_registry.json", "r", encoding="utf-8") as f:
    vendor_data = json.load(f)

vendors = {
    v["gstin"]: v
    for v in vendor_data.get("vendors", [])
    if v.get("gstin")
}


@app.route("/api/gst/validate-gstin", methods=["POST"])
def validate_gstin():
    data = request.json
    gstin = data.get("gstin", "").upper().strip()

    # Basic format validation
    if len(gstin) != 15 or not gstin.isalnum():
        return jsonify({
            "valid": False,
            "error": "INVALID_FORMAT",
            "message": "GSTIN must be 15 characters alphanumeric"
        }), 400

    vendor = vendors.get(gstin)
    if not vendor:
        return jsonify({
            "valid": False,
            "error": "NOT_FOUND",
            "message": "GSTIN not registered in GST system"
        }), 404

    response = {
        "valid": True,
        "gstin": gstin,
        "legal_name": vendor.get("legal_name"),
        "trade_name": vendor.get("trade_name"),
        "status": vendor.get("status", "ACTIVE"),
        "state_code": vendor.get("state_code"),
        "state": vendor.get("state"),
        "taxpayer_type": vendor.get("gst_filing_status", "Regular")
    }

    return jsonify(response)


if __name__ == "__main__":
    app.run(port=8080, debug=True)
