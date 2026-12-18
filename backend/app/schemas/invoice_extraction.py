
from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ExtractionBase(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        allow_inf_nan=False,
    )


# -----------------------------------------
# Exporter information
# -----------------------------------------

class ExporterExtraction(ExtractionBase):
    company_name: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    postal_code: str | None = None

    iec_code: str | None = None
    iec_type: str | None = None
    gstin: str | None = None
    pan_number: str | None = None
    ad_code: str | None = None

    is_manufacturer: bool | None = None


# -----------------------------------------
# Consignee information
# -----------------------------------------

class ConsigneeExtraction(ExtractionBase):
    name: str | None = None
    address: str | None = None
    city: str | None = None
    state: str | None = None
    country: str | None = None
    postal_code: str | None = None


# -----------------------------------------
# Cargo and shipment information
# -----------------------------------------

class CargoExtraction(ExtractionBase):
    nature_of_cargo: str | None = None

    number_of_packages: int | None = Field(
        default=None, ge=0
    )

    package_unit: str | None = None

    gross_weight: Decimal | None = Field(
        default=None, ge=0
    )

    net_weight: Decimal | None = Field(
        default=None, ge=0
    )

    weight_unit: str | None = None
    marks_and_numbers: str | None = None

    port_of_loading: str | None = None
    port_of_discharge: str | None = None
    country_of_discharge: str | None = None

    final_destination_port: str | None = None
    final_destination_country: str | None = None
    state_of_origin: str | None = None

    airway_bill_number: str | None = None
    remarks: str | None = None


# -----------------------------------------
# Invoice financial information
# -----------------------------------------

class InvoiceFinancialExtraction(ExtractionBase):
    currency: str | None = None
    exchange_rate: Decimal | None = None
    exchange_rate_effective_date: date | None = None

    total_product_value: Decimal | None = None

    freight: Decimal | None = None
    insurance: Decimal | None = None

    commission: Decimal | None = None
    commission_percentage: Decimal | None = None

    discount: Decimal | None = None
    discount_percentage: Decimal | None = None

    packing_charges: Decimal | None = None
    other_charges: Decimal | None = None

    total_invoice_value: Decimal | None = None

    fob_value: Decimal | None = None
    fob_value_inr: Decimal | None = None


# -----------------------------------------
# Individual invoice products
# -----------------------------------------

class ProductExtraction(ExtractionBase):
    serial_number: str | None = None

    item_name: str | None = None
    item_description: str | None = None

    hsn_ritc_code: str | None = None

    quantity: Decimal | None = None
    unit: str | None = None

    rate: Decimal | None = None
    per: Decimal | None = None
    product_value: Decimal | None = None

    manufacturer_name: str | None = None
    batch_number: str | None = None

    manufacturing_date: date | None = None
    expiry_date: date | None = None
    best_before: str | None = None

    country_of_origin: str | None = None

    source_pages: list[int] = Field(
        default_factory=list
    )


# -----------------------------------------
# Advanced customs compliance
# Separate from default AI extraction
# -----------------------------------------

class ProductComplianceExtraction(ExtractionBase):
    split: bool | None = None
    scheme_code: str | None = None

    quantity_kg: Decimal | None = None
    pmv_value: Decimal | None = None

    rodtep_applicable: bool | None = None
    rodtep_rate: Decimal | None = None
    rodtep_amount: Decimal | None = None

    trade_type: str | None = None
    rewards_applicable: bool | None = None

    gst_payment_type: str | None = None
    lut_reference: str | None = None

    taxable_value: Decimal | None = None
    igst_rate: Decimal | None = None
    igst_amount: Decimal | None = None

    ccs_rate: Decimal | None = None
    ccs_amount: Decimal | None = None

    drawback_number: str | None = None
    drawback_brand_rate: Decimal | None = None
    drawback_quantity: Decimal | None = None
    drawback_amount: Decimal | None = None

    db001: bool | None = None
    db002: bool | None = None
    db003: bool | None = None

    end_use: str | None = None

    district_of_origin: str | None = None
    state_of_origin: str | None = None
    district_state_code: str | None = None

    transit_country: str | None = None
    third_party: bool | None = None

    formula_number: str | None = None
    be_invoice_number: str | None = None
    be_item_number: str | None = None
    ig_notification: str | None = None


# -----------------------------------------
# Complete commercial invoice
# -----------------------------------------

class CommercialInvoiceExtraction(ExtractionBase):
    invoice_number: str | None = None
    invoice_date: date | None = None

    invoice_terms: str | None = None
    place_of_terms: str | None = None

    payment_terms: str | None = None
    payment_days: int | None = None

    exporter_contract_number: str | None = None

    buyer_name: str | None = None
    buyer_address: str | None = None
    buyer_country: str | None = None

    financials: InvoiceFinancialExtraction = Field(
        default_factory=InvoiceFinancialExtraction
    )

    items: list[ProductExtraction] = Field(
        default_factory=list
    )

    source_pages: list[int] = Field(
        default_factory=list
    )

    remarks: str | None = None


# -----------------------------------------
# Extraction warnings
# -----------------------------------------

class ExtractionWarning(ExtractionBase):
    field_path: str | None = None
    message: str

    source_page: int | None = Field(
        default=None, ge=1
    )


# -----------------------------------------
# Complete document extraction result
# -----------------------------------------

class DocumentExtractionResult(ExtractionBase):
    document_type: str | None = None

    exporter: ExporterExtraction = Field(
        default_factory=ExporterExtraction
    )

    consignee: ConsigneeExtraction = Field(
        default_factory=ConsigneeExtraction
    )

    cargo: CargoExtraction = Field(
        default_factory=CargoExtraction
    )

    invoices: list[CommercialInvoiceExtraction] = Field(
        default_factory=list
    )

    warnings: list[ExtractionWarning] = Field(
        default_factory=list
    )
