# -*- coding: utf-8 -*-
"""
VyaparBill Pro  -  Offline billing app (Kivy + SQLite + fpdf)
Single file app.  Run on PC/Pydroid:  python main.py
Key generator (seller side):          python main.py genkey 5
"""
import os, gc, sys, re, csv, json, hmac, shutil, sqlite3, hashlib, calendar, webbrowser
from datetime import date, datetime, timedelta
from urllib.parse import quote, urlopen

# =====================================================================
#  SETTINGS  (Update these values before building)
# =====================================================================
APP_NAME = "VyaparBill Pro"
SELLER_WHATSAPP = "918941875809"     # <-- WhatsApp number with country code, without +
PRO_ORIGINAL_PRICE_TEXT = "Rs 3,999 (1 Month)"
PRO_PRICE_TEXT = "Only Rs 999 for 6 Months" # <-- Offer price text
LICENSE_MONTHS = 6                   # License validity in months from activation
FREE_TRIAL_DAYS = 7                  # Free Pro trial days on first install
RENEW_WINDOW_DAYS = 30               # Days before expiry when renewal is allowed
VERIFY_URL = ""                      # Optional server URL for online verification
SECRET = b"RAHUL-THIS-SECRET-CODE-BUILD-2026"   # <-- Change secret before build
FREE_BILL_LIMIT = 15                 # Max bills in free version after trial (0 = unlimited)

# =====================================================================
#  LICENSE (HMAC based)   key format: VPRO-XXXX-XXXX-XXXX
# =====================================================================
ALPH = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def _sig(body):
    h = hmac.new(SECRET, body.encode(), hashlib.sha256).digest()
    return "".join(ALPH[b % 32] for b in h[:4])


def make_key(seed):
    h = hashlib.sha256(("seed:" + str(seed)).encode() + SECRET).digest()
    g = "".join(ALPH[b % 32] for b in h[:8])
    g1, g2 = g[:4], g[4:]
    return "VPRO-%s-%s-%s" % (g1, g2, _sig("VPRO" + g1 + g2))


ALLOW_TEST_KEYS = False
TEST_KEYS = ["VPRO-TEST-7777-AAAA", "VPRO-TEST-8888-BBBB"]


def norm_key(key):
    k = re.sub(r"[^A-Z0-9]", "", str(key).upper())
    if len(k) == 16 and k.startswith("VPRO"):
        return "VPRO-%s-%s-%s" % (k[4:8], k[8:12], k[12:16])
    return k


def check_key(key):
    k = norm_key(key)
    if ALLOW_TEST_KEYS and k in TEST_KEYS:
        return True
    p = k.split("-")
    if len(p) != 4 or p[0] != "VPRO" or any(len(x) != 4 for x in p):
        return False
    if any(c not in ALPH for c in "".join(p[1:])):
        return False
    return hmac.compare_digest(_sig("VPRO" + p[1] + p[2]), p[3])


def online_verify(key):
    if not VERIFY_URL:
        return True
    try:
        with urlopen(VERIFY_URL + ("&" if "?" in VERIFY_URL else "?") + "key=" + quote(key), timeout=6) as r:
            return bool(json.loads(r.read().decode("utf-8")).get("valid", False))
    except Exception:
        return True


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "checkkey":
    print("VALID" if check_key(sys.argv[2]) else "INVALID", "->", norm_key(sys.argv[2]))
    sys.exit(0)

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "genkey":
    if SECRET.startswith(b"CHANGE-THIS"):
        print("WARNING: SECRET is still default - change it before release!")
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    import time
    for i in range(n):
        print(make_key("%s-%s" % (time.time(), i)))
    sys.exit(0)

# =====================================================================
#  TRANSLATIONS  (Pure English & Pure Hindi - No Hinglish)
# =====================================================================
STRINGS = {
    "en": {
        "dashboard": "Dashboard",
        "create_bill": "Create Bill / POS",
        "bills_list": "Bills & Invoices",
        "inventory": "Inventory & HSN",
        "warranty": "Warranty Tracker",
        "khata": "Parties / Ledger",
        "expenses": "Expenses",
        "reports": "GST & Reports",
        "firms": "Manage Firms",
        "license": "Upgrade / Access Key",
        "menu": "MENU",
        "navigation": "Navigation",
        "free_banner": "[b]FREE Version[/b]: Dashboard, Bill Creation, and Bills List are free.\nUpgrade to Pro for GST, Inventory, Warranty, Ledger, and Reports.",
        "trial_banner": "[b][color=#0f766e]7-DAY FREE PRO TRIAL ACTIVE[/color][/b] (%d days left)\nAll Pro features unlocked for 7 days. %s — Hurry!",
        "upgrade_btn": "Upgrade to Pro / Enter Access Key",
        "pro_expiring": "[color=#c0392b][b]Pro expires in %d days (%s). Please renew.[/b][/color]",
        "today_sale": "Today's Sale",
        "month_sale": "This Month's Sale",
        "total_due": "Total Due",
        "bills_count": "Bills Created",
        "bills_free_limit": "Bills (Free Limit)",
        "month_exp": "Monthly Expense",
        "low_stock": "Low Stock Items",
        "last_7_days": "[b]Last 7 Days[/b]  (Blue = Sale%s)",
        "red_exp": ", Red = Expense",
        "edit_shop": "Edit Shop Details (Name, Phone, Address)",
        "bill_type": "Bill Type",
        "bill_edit": "EDIT BILL: ",
        "firm": "Firm",
        "inv_no_lbl": "Invoice / Bill Number (Edit to set starting series)",
        "inv_no_hint": "Auto or Manual (e.g. 1 or INV-0001)",
        "bill_date": "Bill Date",
        "customer": "Customer Details",
        "walkin_cust": "-- New / Walk-in Customer --",
        "cust_name": "Customer Name",
        "phone": "Phone Number",
        "cust_gstin": "Customer GSTIN (Optional)",
        "cust_addr": "Customer Address",
        "place_supply": "Place of Supply (State)",
        "items": "Items",
        "item_name": "Item Name",
        "hsn_sac": "HSN/SAC",
        "qty": "Qty",
        "rate": "Rate",
        "disc_pct": "Disc%",
        "serial_no": "Serial / IMEI Number",
        "amount_gst": "Amount\n(Incl. GST)",
        "add_manual": "+ Add Item Manually",
        "add_inv": "+ From Inventory",
        "extra_charges": "Extra Charges (Packing / Transport) Rs",
        "paid_hint": "Amount Paid (Leave blank = Fully Paid)",
        "edit_pay_note": "To modify payments, click [b]Payment[/b] on the Bills list.\nBalance due updates automatically.",
        "update_bill": "UPDATE BILL",
        "save_bill": "SAVE BILL & PREVIEW",
        "sub_total": "Sub-total",
        "discount": "Discount",
        "taxable": "Taxable Value",
        "extra": "Extra Charges",
        "round_off": "Round-off",
        "total": "TOTAL",
        "excess_paid": "[color=#c0392b][b]EXCESS PAID: Return Rs %.2f[/b][/color]",
        "due_credit": "[color=#d35400][b]Balance Due (Credit): Rs %.2f[/b][/color]",
        "err_no_item": "Please add at least one item with quantity greater than 0.",
        "err_free_limit": "Free version limit is %d bills",
        "err_gst_cust": "Customer name is required for a GST Invoice.",
        "err_dup_no": "Invoice number '%s' already exists for this bill type. Please enter a different number.",
        "err_due_cust": "Rs %.2f will remain unpaid.\nPlease enter the customer's name for credit billing, or collect full payment.",
        "excess_title": "Excess Payment Received",
        "excess_msg": "[b][color=#c0392b]Customer paid EXCESS amount![/color][/b]\nBill Total: Rs %.2f\nReceived: Rs %.2f\n[b]Change to Return: Rs %.2f[/b]",
        "return_change": "Returned Rs %.2f Change",
        "keep_advance": "Keep as Advance in Ledger",
        "cancel_edit_paid": "Cancel - Edit Paid Amount",
        "short_title": "Partial Payment Received",
        "short_msg": "[b][color=#d35400]Partial payment received![/color][/b]\nBill Total: Rs %.2f\nReceived: Rs %.2f\n[b]Balance Due: Rs %.2f[/b]\nCustomer: %s",
        "save_credit": "Yes, Save Balance as Credit",
        "go_back": "Go Back (Edit Amount)",
        "bill_saved": "[b]Bill %s saved successfully![/b]",
        "view_a4": "Full Page Preview (A4)",
        "view_80mm": "80mm Thermal Receipt",
        "share_wa": "Share via WhatsApp / Text",
        "new_bill": "Create New Bill",
        "search_bills": "Search: Bill No / Customer / Phone",
        "all_bills": "All Bills",
        "due_bills": "Unpaid / Due",
        "paid_bills": "Fully Paid",
        "total_due_lbl": "Total Due",
        "from_date": "From: Select Date",
        "to_date": "To: Select Date",
        "received_lbl": "Paid",
        "due_lbl": "DUE",
        "fully_paid": "Fully Paid",
        "view_btn": "Preview",
        "pay_btn": "Payment",
        "edit_btn": "Edit",
        "del_btn": "Delete",
        "repeat_btn": "Repeat",
        "del_bill_q": "Delete bill %s?",
        "no_bills": "No bills found.",
        "load_more": "Load More (%d more)",
        "search_item": "Search item...",
        "add_btn": "+ Add",
        "inv_empty": "Inventory is empty. Please add items in Inventory first.",
        "select_item": "Select Item",
        "item_saved": "Item saved.",
        "name_req": "Name is required.",
        "search_war": "Search: Serial / IMEI / Item / Customer",
        "no_war": "No warranty items found. Select a warranty period when creating a bill.",
        "to_receive": "To Receive",
        "to_pay": "To Pay",
        "settled": "Account Settled",
        "new_party": "+ New Party",
        "jama_btn": "Receive",
        "udhaar_btn": "Credit",
        "hist_btn": "History",
        "month_exp_lbl": "This Month's Expenses",
        "add_exp": "+ Add Expense",
        "new_exp": "New Expense",
        "exp_title_lbl": "Expense Title (Rent / Electricity / Tea...)",
        "amount_lbl": "Amount (Rs)",
        "note_lbl": "Note (Optional)",
        "export_csv": "Export CSV (GSTR-1, HSN, Bills, Stock, Ledger)",
        "db_backup": "Create Database Backup",
        "new_firm": "+ New Firm",
        "active_lbl": "(ACTIVE)",
        "use_btn": "Use",
        "ok": "OK",
        "cancel": "Cancel",
        "yes": "Yes",
        "close": "Close",
        "save": "Save",
        "print_btn": "Print",
        "pdf_save": "Save PDF",
        "share_btn": "Share",
        "pay_plus": "Payment +",
        "select_date": "Select Date: Day / Month / Year",
        "today": "Today",
        "yesterday": "Yesterday",
        "clear_date": "Clear Date (Show All)",
        "pro_feature": "PRO Feature",
        "upsell_msg": "[b]%s[/b]\nThis is a PRO feature. Enter an Access Key to unlock.\nOffer: [s]%s[/s] -> [b][color=#0f766e]%s[/color][/b] — Hurry!",
        "enter_key": "Enter Access Key",
        "buy_key": "Buy Key (WhatsApp)",
        "later": "Later",
        "daily_offer_title": "Special Pro Offer — Hurry!",
        "daily_offer_msg": "[b][color=#1e1b4b]Unlock VyaparBill Pro![/color][/b]\n\nBuy Pro:  [s][color=#c0392b]%s[/color][/s]\nSpecial Offer:  [b][color=#0f766e]%s[/color][/b]\n\n[b]HURRY![/b] Limited time offer for 6 months full access.",
        "cash_cust": "Cash Customer",
        "pay_record": "PAYMENT RECORD",
        "no_pay_yet": "No payments recorded yet.",
        "total_received": "Total Received",
        "rem_due": "BALANCE DUE",
        "change_ret": "Change Returned",
        "auth_sign": "Authorised Signatory",
        "default_terms": "Thank you! Visit again.",
        "font_missing_title": "Hindi Font Missing",
        "font_missing_msg": "Devanagari font was not found on this device.\nDownloading font automatically if internet is available, or place 'NotoSansDevanagari-Regular.ttf' in the app folder.",
    },
    "hi": {
        "dashboard": "मुख्य पृष्ठ",
        "create_bill": "नया बिल बनाएं",
        "bills_list": "सभी बिल और रसीदें",
        "inventory": "स्टॉक और सामान",
        "warranty": "वारंटी विवरण",
        "khata": "ग्राहक और बहीखाता",
        "expenses": "दैनिक खर्च",
        "reports": "जीएसटी और रिपोर्ट",
        "firms": "फर्म प्रबंधन",
        "license": "प्रो सदस्यता / कुंजी",
        "menu": "मेनू",
        "navigation": "विकल्प सूची",
        "free_banner": "[b]निःशुल्क संस्करण[/b]: मुख्य पृष्ठ, बिल बनाना और बिल सूची निःशुल्क हैं।\nजीएसटी, स्टॉक, वारंटी, बहीखाता और रिपोर्ट के लिए प्रो कुंजी प्राप्त करें।",
        "trial_banner": "[b][color=#0f766e]7-दिन का निःशुल्क प्रो ट्रायल सक्रिय[/color][/b] (%d दिन शेष)\n7 दिनों तक सभी प्रो सुविधाएं उपलब्ध हैं। %s — जल्दी करें!",
        "upgrade_btn": "प्रो संस्करण लें / कुंजी दर्ज करें",
        "pro_expiring": "[color=#c0392b][b]प्रो सदस्यता %d दिनों में समाप्त होगी (%s)। कृपया नवीनीकरण करें।[/b][/color]",
        "today_sale": "आज की बिक्री",
        "month_sale": "इस माह की बिक्री",
        "total_due": "कुल बकाया राशि",
        "bills_count": "कुल बने बिल",
        "bills_free_limit": "बिल (निःशुल्क सीमा)",
        "month_exp": "इस माह का खर्च",
        "low_stock": "कम स्टॉक वाले सामान",
        "last_7_days": "[b]पिछले 7 दिन[/b]  (नीला = बिक्री%s)",
        "red_exp": ", लाल = खर्च",
        "edit_shop": "दुकान का विवरण बदलें (नाम, फ़ोन, पता)",
        "bill_type": "बिल का प्रकार",
        "bill_edit": "बिल सुधारें: ",
        "firm": "फर्म",
        "inv_no_lbl": "इनवॉइस / बिल संख्या (स्वयं बदलने पर आगे इसी क्रम से चलेगा)",
        "inv_no_hint": "स्वतः या स्वयं दर्ज करें (जैसे 1 या INV-0001)",
        "bill_date": "बिल की तिथि",
        "customer": "ग्राहक का विवरण",
        "walkin_cust": "-- नया / सामान्य ग्राहक --",
        "cust_name": "ग्राहक का नाम",
        "phone": "मोबाइल नंबर",
        "cust_gstin": "ग्राहक जीएसटी नंबर (वैकल्पिक)",
        "cust_addr": "ग्राहक का पता",
        "place_supply": "आपूर्ति का स्थान (राज्य)",
        "items": "सामान विवरण",
        "item_name": "सामान का नाम",
        "hsn_sac": "एचएसएन कोड",
        "qty": "मात्रा",
        "rate": "दर",
        "disc_pct": "छूट%",
        "serial_no": "सीरियल / आईएमईआई नंबर",
        "amount_gst": "कुल राशि\n(जीएसटी सहित)",
        "add_manual": "+ नया सामान जोड़ें",
        "add_inv": "+ स्टॉक से चुनें",
        "extra_charges": "अतिरिक्त शुल्क (पैकिंग / भाड़ा) रु.",
        "paid_hint": "प्राप्त राशि (खाली छोड़ने पर पूरा भुगतान माना जाएगा)",
        "edit_pay_note": "भुगतान बदलने के लिए बिल सूची में [b]भुगतान[/b] बटन दबाएं।\nबकाया राशि स्वतः अपडेट हो जाएगी।",
        "update_bill": "बिल अपडेट करें",
        "save_bill": "बिल सुरक्षित करें और देखें",
        "sub_total": "उप-योग",
        "discount": "छूट",
        "taxable": "कर योग्य राशि",
        "extra": "अतिरिक्त शुल्क",
        "round_off": "पूर्णांकन",
        "total": "कुल योग",
        "excess_paid": "[color=#c0392b][b]अतिरिक्त राशि प्राप्त: रु. %.2f वापस लौटाएं[/b][/color]",
        "due_credit": "[color=#d35400][b]बकाया राशि (उधार): रु. %.2f[/b][/color]",
        "err_no_item": "कृपया कम से कम एक सामान जोड़ें जिसकी मात्रा 0 से अधिक हो।",
        "err_free_limit": "निःशुल्क संस्करण में अधिकतम %d बिल ही बनाए जा सकते हैं",
        "err_gst_cust": "जीएसटी इनवॉइस के लिए ग्राहक का नाम अनिवार्य है।",
        "err_dup_no": "इनवॉइस संख्या '%s' पहले से मौजूद है। कृपया दूसरी संख्या दर्ज करें।",
        "err_due_cust": "रु. %.2f बकाया रहेगा।\nउधार बिल के लिए ग्राहक का नाम दर्ज करें, या पूरा भुगतान लें।",
        "excess_title": "अतिरिक्त भुगतान प्राप्त",
        "excess_msg": "[b][color=#c0392b]ग्राहक ने बिल से अधिक राशि दी है![/color][/b]\nकुल बिल: रु. %.2f\nप्राप्त राशि: रु. %.2f\n[b]वापस लौटाने योग्य राशि: रु. %.2f[/b]",
        "return_change": "रु. %.2f वापस लौटा दिए",
        "keep_advance": "अग्रिम (जमा) खाते में रखें",
        "cancel_edit_paid": "रद्द करें - प्राप्त राशि बदलें",
        "short_title": "आंशिक भुगतान प्राप्त",
        "short_msg": "[b][color=#d35400]बिल से कम राशि प्राप्त हुई है![/color][/b]\nकुल बिल: रु. %.2f\nप्राप्त राशि: रु. %.2f\n[b]शेष बकाया राशि: रु. %.2f[/b]\nग्राहक: %s",
        "save_credit": "हाँ, बकाया राशि उधार में सुरक्षित करें",
        "go_back": "वापस जाएं (राशि सुधारें)",
        "bill_saved": "[b]बिल %s सफलतापूर्वक सुरक्षित हो गया![/b]",
        "view_a4": "पूर्ण पृष्ठ पूर्वावलोकन (A4)",
        "view_80mm": "80mm थर्मल रसीद",
        "share_wa": "व्हाट्सएप / संदेश भेजें",
        "new_bill": "नया बिल बनाएं",
        "search_bills": "खोजें: बिल संख्या / ग्राहक / फ़ोन",
        "all_bills": "सभी बिल",
        "due_bills": "बकाया बिल",
        "paid_bills": "पूर्ण भुगतान",
        "total_due_lbl": "कुल बकाया",
        "from_date": "तिथि से चुनें",
        "to_date": "तिथि तक चुनें",
        "received_lbl": "प्राप्त",
        "due_lbl": "बकाया",
        "fully_paid": "पूर्ण भुगतान",
        "view_btn": "देखें",
        "pay_btn": "भुगतान",
        "edit_btn": "सुधारें",
        "del_btn": "हटाएं",
        "repeat_btn": "दोहराएं",
        "del_bill_q": "क्या आप बिल %s को हटाना चाहते हैं?",
        "no_bills": "कोई बिल नहीं मिला।",
        "load_more": "और दिखाएं (%d और)",
        "search_item": "सामान खोजें...",
        "add_btn": "+ जोड़ें",
        "inv_empty": "स्टॉक खाली है। कृपया पहले स्टॉक में सामान जोड़ें।",
        "select_item": "सामान चुनें",
        "item_saved": "सामान सुरक्षित हो गया।",
        "name_req": "नाम दर्ज करना अनिवार्य है।",
        "search_war": "खोजें: सीरियल / आईएमईआई / सामान / ग्राहक",
        "no_war": "कोई वारंटी वाला सामान नहीं मिला। बिल बनाते समय वारंटी चुनें।",
        "to_receive": "लेना है",
        "to_pay": "देना है",
        "settled": "हिसाब बराबर",
        "new_party": "+ नया खाता",
        "jama_btn": "जमा",
        "udhaar_btn": "उधार",
        "hist_btn": "विवरण",
        "month_exp_lbl": "इस माह का कुल खर्च",
        "add_exp": "+ नया खर्च जोड़ें",
        "new_exp": "नया खर्च",
        "exp_title_lbl": "खर्च का विवरण (किराया / बिजली / चाय...)",
        "amount_lbl": "राशि (रु.)",
        "note_lbl": "टिप्पणी (वैकल्पिक)",
        "export_csv": "सीएसवी निर्यात (GSTR-1, HSN, बिल, स्टॉक, खाता)",
        "db_backup": "डेटाबेस बैकअप लें",
        "new_firm": "+ नई फर्म जोड़ें",
        "active_lbl": "(सक्रिय)",
        "use_btn": "चुनें",
        "ok": "ठीक है",
        "cancel": "रद्द करें",
        "yes": "हाँ",
        "close": "बंद करें",
        "save": "सुरक्षित करें",
        "print_btn": "प्रिंट करें",
        "pdf_save": "पीडीएफ सुरक्षित करें",
        "share_btn": "साझा करें",
        "pay_plus": "भुगतान +",
        "select_date": "तिथि चुनें: दिन / माह / वर्ष",
        "today": "आज",
        "yesterday": "कल",
        "clear_date": "तिथि हटाएं (सभी दिखाएं)",
        "pro_feature": "प्रो सुविधा",
        "upsell_msg": "[b]%s[/b]\nयह एक प्रो सुविधा है। इसे खोलने के लिए एक्सेस कुंजी दर्ज करें।\nऑफर: [s]%s[/s] -> [b][color=#0f766e]%s[/color][/b] — जल्दी करें!",
        "enter_key": "एक्सेस कुंजी दर्ज करें",
        "buy_key": "कुंजी खरीदें (व्हाट्सएप)",
        "later": "बाद में",
        "daily_offer_title": "विशेष प्रो ऑफर — जल्दी करें!",
        "daily_offer_msg": "[b][color=#1e1b4b]VyaparBill Pro अनलॉक करें![/color][/b]\n\nखरीदें प्रो:  [s][color=#c0392b]%s[/color][/s]\nविशेष ऑफर:  [b][color=#0f766e]%s[/color][/b]\n\n[b]जल्दी करें![/b] 6 महीने के लिए विशेष ऑफर।",
        "cash_cust": "नकद ग्राहक",
        "pay_record": "भुगतान विवरण",
        "no_pay_yet": "अभी तक कोई भुगतान दर्ज नहीं है।",
        "total_received": "कुल प्राप्त राशि",
        "rem_due": "शेष बकाया राशि",
        "change_ret": "वापस लौटाई गई राशि",
        "auth_sign": "अधिकृत हस्ताक्षरकर्ता",
        "default_terms": "धन्यवाद! पुनः पधारें।",
        "font_missing_title": "हिन्दी फ़ॉन्ट उपलब्ध नहीं है",
        "font_missing_msg": "आपके फ़ोन पर देवनागरी फ़ॉन्ट नहीं मिला।\nइंटरनेट उपलब्ध होने पर फ़ॉन्ट स्वतः डाउनलोड हो रहा है, या ऐप फ़ोल्डर में 'NotoSansDevanagari-Regular.ttf' फ़ाइल रखें।",
    }
}

LANG = "en"


def tr(key, *args):
    txt = STRINGS.get(LANG, STRINGS["en"]).get(key, STRINGS["en"].get(key, key))
    if args:
        try:
            return txt % args
        except Exception:
            return txt
    return txt


# =====================================================================
#  UNICODE / HINDI FONT RESOLVER (Fixes box rendering on Android/Pydroid)
# =====================================================================
_APP_DIR = os.path.dirname(os.path.abspath(__file__))
_FONT_CANDIDATES = [
    os.path.join(_APP_DIR, "NotoSansDevanagari-Regular.ttf"),
    os.path.join(_APP_DIR, "NotoSansDevanagari.ttf"),
    os.path.join(_APP_DIR, "Mangal.ttf"),
    os.path.join(_APP_DIR, "unicode.ttf"),
    "/system/fonts/NotoSansDevanagari-Regular.ttf",
    "/system/fonts/NotoSansDevanagariUI-Regular.ttf",
    "/system/fonts/NotoSerifDevanagari-Regular.ttf",
    "/system/fonts/DroidSansDevanagari-Regular.ttf",
    "/system/fonts/KohinoorDevanagari-Regular.ttf",
    "/system/fonts/Hind-Regular.ttf",
    "/system/fonts/SamsungSans-Regular.ttf",
    "/system/fonts/DroidSansFallback.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansDevanagariUI-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansDevanagari-Regular.otf",
    "/usr/share/fonts/truetype/lohit-devanagari/Lohit-Devanagari.ttf",
    "C:/Windows/Fonts/mangal.ttf",
    "C:/Windows/Fonts/Nirmala.ttf",
    "C:/Windows/Fonts/kokila.ttf",
    "/Library/Fonts/Arial Unicode.ttf",
    "/System/Library/Fonts/Kohinoor.ttc",
]


def _scan_system_devanagari_fonts():
    search_dirs = ["/system/fonts", "/product/fonts", "/usr/share/fonts", "C:/Windows/Fonts"]
    keywords = ("devanagari", "mangal", "nirmala", "kohinoor", "lohit", "hind", "poppins", "noto")
    found = []
    for d in search_dirs:
        if not os.path.isdir(d):
            continue
        try:
            for root_dir, _, files in os.walk(d):
                for fn in files:
                    low = fn.lower()
                    if low.endswith(".ttf") and any(k in low for k in keywords):
                        full = os.path.join(root_dir, fn)
                        score = 0 if any(x in low for x in ("devanagari", "mangal", "nirmala", "lohit", "kohinoor")) else 1
                        found.append((score, full))
        except Exception:
            continue
    found.sort(key=lambda x: x[0])
    return [f[1] for f in found]


def find_unicode_font(extra_dir=None):
    cands = []
    if extra_dir:
        cands.extend([
            os.path.join(extra_dir, "NotoSansDevanagari-Regular.ttf"),
            os.path.join(extra_dir, "unicode.ttf"),
        ])
    cands.extend(_FONT_CANDIDATES)
    for f in cands:
        if os.path.isfile(f) and os.path.getsize(f) > 10240:
            return f
    for f in _scan_system_devanagari_fonts():
        if os.path.isfile(f) and os.path.getsize(f) > 10240:
            return f
    return None


def ensure_hindi_font(target_dir, on_ready=None):
    existing = find_unicode_font(target_dir)
    if existing:
        return existing
    os.makedirs(target_dir, exist_ok=True)
    dest = os.path.join(target_dir, "NotoSansDevanagari-Regular.ttf")
    urls = [
        "https://raw.githubusercontent.com/googlefonts/noto-fonts/main/hinted/ttf/NotoSansDevanagari/NotoSansDevanagari-Regular.ttf",
        "https://github.com/google/fonts/raw/main/ofl/notosansdevanagari/NotoSansDevanagari%5Bwdth%2Cwght%5D.ttf",
    ]

    def worker():
        for u in urls:
            try:
                with urlopen(u, timeout=12) as resp:
                    data = resp.read()
                if len(data) > 30000:
                    tmp = dest + ".tmp"
                    with open(tmp, "wb") as fp:
                        fp.write(data)
                    os.replace(tmp, dest)
                    if on_ready:
                        on_ready(dest)
                    return
            except Exception:
                continue

    import threading
    threading.Thread(target=worker, daemon=True).start()
    return None


# =====================================================================
#  PURE LOGIC  (numbers, DB, billing, reports, PDF)
# =====================================================================
STATES = ["Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana",
          "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur",
          "Meghalaya", "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana",
          "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal", "Delhi", "Jammu & Kashmir", "Ladakh",
          "Chandigarh", "Puducherry", "Andaman & Nicobar", "Dadra & Nagar Haveli and Daman & Diu", "Lakshadweep"]
KINDS = ["Cash Memo", "GST Invoice", "Estimate", "Challan"]
KIND_LABEL = {
    "en": {"Cash Memo": "Cash Memo / Non-GST Bill", "GST Invoice": "GST Tax Invoice",
           "Estimate": "Estimate / Quotation", "Challan": "Delivery Challan"},
    "hi": {"Cash Memo": "नकद रसीद / गैर-जीएसटी बिल", "GST Invoice": "जीएसटी कर इनवॉइस",
           "Estimate": "अनुमान / कोटेशन", "Challan": "डिलीवरी चालान"}
}
PAY_MODES = ["Cash", "UPI", "Card", "Bank", "Credit / Udhaar"]
GST_OPTS = ["GST 0%", "GST 5%", "GST 12%", "GST 18%", "GST 28%"]
WAR_OPTS = ["No Warranty", "3 Months", "6 Months", "12 Months", "18 Months", "24 Months", "36 Months"]
UNITS = ["Pcs", "Kg", "Gm", "Ltr", "Mtr", "Box", "Set", "Pair", "Dozen", "Nos"]
SALE_KINDS = "('GST Invoice','Cash Memo')"


def get_kind_label(k):
    return KIND_LABEL.get(LANG, KIND_LABEL["en"]).get(k, k)


def num(s, default=0.0):
    try:
        return float(str(s).strip().replace(",", ""))
    except Exception:
        return default


def pnum(s):
    m = re.search(r"[\d.]+", str(s))
    return float(m.group()) if m else 0.0


def fmt(v):
    try:
        v = float(v)
        return str(int(v)) if v == int(v) else ("%.4f" % v).rstrip("0").rstrip(".")
    except Exception:
        return str(v or "")


def gst_text(v):
    return "GST %s%%" % fmt(v)


def war_text(m):
    return "No Warranty" if not m else "%d Months" % int(m)


def add_months(d, m):
    y = d.year + (d.month - 1 + m) // 12
    mo = (d.month - 1 + m) % 12 + 1
    return date(y, mo, min(d.day, calendar.monthrange(y, mo)[1]))


def inr_words(n):
    n = int(round(n))
    if n == 0:
        return "Zero Rupees Only"
    ones = ("Zero One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen Fifteen "
            "Sixteen Seventeen Eighteen Nineteen").split()
    tens = ["", ""] + "Twenty Thirty Forty Fifty Sixty Seventy Eighty Ninety".split()

    def two(x):
        return ones[x] if x < 20 else tens[x // 10] + (" " + ones[x % 10] if x % 10 else "")

    def three(x):
        s = ""
        if x >= 100:
            s = ones[x // 100] + " Hundred"
            x %= 100
        if x:
            s += (" " if s else "") + two(x)
        return s

    parts = []
    for div, name in ((10 ** 7, "Crore"), (10 ** 5, "Lakh"), (1000, "Thousand")):
        q, n = divmod(n, div)
        if q:
            parts.append(three(q) + " " + name)
    if n:
        parts.append(three(n))
    return " ".join(parts) + " Rupees Only"


def calc_lines(lines, taxed, inter, extra=0.0):
    out = []
    t = dict(sub=0.0, disc=0.0, taxable=0.0, cgst=0.0, sgst=0.0, igst=0.0)
    for l in lines:
        q, r, d = l["qty"], l["rate"], l["disc"]
        g = l["gst"] if taxed else 0.0
        base = q * r
        taxable = base * (1 - d / 100.0)
        tax = taxable * g / 100.0
        c = dict(l)
        c.update(gst=g, taxable=round(taxable, 2), tax=round(tax, 2), amount=round(taxable + tax, 2))
        out.append(c)
        t["sub"] += base
        t["disc"] += base - taxable
        t["taxable"] += taxable
        if inter:
            t["igst"] += tax
        else:
            t["cgst"] += tax / 2
            t["sgst"] += tax / 2
    for k in t:
        t[k] = round(t[k], 2)
    raw = t["taxable"] + t["cgst"] + t["sgst"] + t["igst"] + extra
    t["extra"] = extra
    t["total"] = float(round(raw))
    t["roundoff"] = round(t["total"] - raw, 2)
    return out, t


def parse_invoice_input(manual_str, default_prefix, next_seq):
    s = str(manual_str or "").strip()
    if not s:
        return next_seq, "%s-%04d" % (default_prefix, next_seq)
    if s.isdigit():
        seq_val = int(s)
        return seq_val, "%s-%04d" % (default_prefix, seq_val)
    m = re.search(r"(\d+)$", s)
    if m:
        seq_val = int(m.group(1))
        return seq_val, s
    return next_seq, s


SCHEMA = """
CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT);
CREATE TABLE IF NOT EXISTS firms(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, gst_on INT DEFAULT 0,
  gstin TEXT DEFAULT '', state TEXT DEFAULT 'Delhi', prefix TEXT DEFAULT 'INV', phone TEXT DEFAULT '',
  upi TEXT DEFAULT '', address TEXT DEFAULT '', terms TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS parties(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, phone TEXT DEFAULT '',
  gstin TEXT DEFAULT '', address TEXT DEFAULT '', state TEXT DEFAULT '', kind TEXT DEFAULT 'Customer');
CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY AUTOINCREMENT, party_id INT, d TEXT, kind TEXT,
  amount REAL, note TEXT DEFAULT '', bill_id INT);
CREATE TABLE IF NOT EXISTS items(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, hsn TEXT DEFAULT '',
  unit TEXT DEFAULT 'Pcs', buy REAL DEFAULT 0, sale REAL DEFAULT 0, gst REAL DEFAULT 0, warranty INT DEFAULT 0,
  stock REAL DEFAULT 0, low REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS bills(id INTEGER PRIMARY KEY AUTOINCREMENT, firm_id INT, kind TEXT, seq INT, no TEXT,
  d TEXT, cname TEXT, cphone TEXT, cgstin TEXT, caddr TEXT, cstate TEXT, party_id INT, sub REAL, taxable REAL,
  cgst REAL, sgst REAL, igst REAL, extra REAL, roundoff REAL, total REAL, mode TEXT, paid REAL, due REAL,
  firm_json TEXT, refund REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS bill_items(id INTEGER PRIMARY KEY AUTOINCREMENT, bill_id INT, item_id INT, name TEXT,
  hsn TEXT, qty REAL, unit TEXT, rate REAL, disc REAL, gst REAL, warranty INT, serial TEXT, taxable REAL,
  tax REAL, amount REAL);
CREATE TABLE IF NOT EXISTS expenses(id INTEGER PRIMARY KEY AUTOINCREMENT, d TEXT, title TEXT, amount REAL,
  note TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS payments(id INTEGER PRIMARY KEY AUTOINCREMENT, bill_id INT, d TEXT, amount REAL,
  mode TEXT DEFAULT 'Cash', note TEXT DEFAULT '');
CREATE INDEX IF NOT EXISTS ix_bills_firm ON bills(firm_id, d);
CREATE INDEX IF NOT EXISTS ix_items_bill ON bill_items(bill_id);
CREATE INDEX IF NOT EXISTS ix_pay_bill ON payments(bill_id);
CREATE INDEX IF NOT EXISTS ix_ledger_party ON ledger(party_id);
"""


class DB:
    def __init__(self, path):
        self.c = sqlite3.connect(path)
        self.c.row_factory = sqlite3.Row
        self.c.execute("PRAGMA synchronous=NORMAL")
        self.c.execute("PRAGMA cache_size=-2000")
        self.c.execute("PRAGMA temp_store=FILE")
        self.c.executescript(SCHEMA)
        try:
            self.c.execute("ALTER TABLE bills ADD COLUMN refund REAL DEFAULT 0")
        except Exception:
            pass
        self.c.execute("INSERT INTO payments(bill_id,d,amount,mode,note) SELECT id,d,paid,'Cash','At time of billing' "
                       "FROM bills WHERE paid>0 AND id NOT IN (SELECT bill_id FROM payments)")
        self.c.commit()
        if not self.val("SELECT COUNT(*) FROM firms"):
            self.x("INSERT INTO firms(name,gst_on,state,prefix,terms) VALUES(?,?,?,?,?)",
                   ("My Shop", 0, "Delhi", "INV", "Thank you! Visit again."))

    def q(self, sql, a=()):
        return [dict(r) for r in self.c.execute(sql, a).fetchall()]

    def row(self, sql, a=()):
        r = self.q(sql, a)
        return r[0] if r else None

    def val(self, sql, a=()):
        r = self.c.execute(sql, a).fetchone()
        return r[0] if r else None

    def x(self, sql, a=()):
        cur = self.c.execute(sql, a)
        self.c.commit()
        return cur.lastrowid

    def get(self, k, d=""):
        v = self.val("SELECT v FROM kv WHERE k=?", (k,))
        return d if v is None else v

    def set(self, k, v):
        self.x("INSERT OR REPLACE INTO kv(k,v) VALUES(?,?)", (k, str(v)))


def get_next_bill_info(db, firm, kind):
    prefix = {"GST Invoice": firm.get("prefix") or "INV", "Cash Memo": "CM", "Estimate": "EST", "Challan": "DC"}[kind]
    last = db.row("SELECT seq FROM bills WHERE firm_id=? AND kind=? ORDER BY id DESC LIMIT 1", (firm["id"], kind))
    if last and last["seq"] is not None:
        next_seq = int(last["seq"]) + 1
    else:
        mx = db.val("SELECT COALESCE(MAX(seq),0) FROM bills WHERE firm_id=? AND kind=?", (firm["id"], kind)) or 0
        next_seq = int(mx) + 1
    return prefix, next_seq, "%s-%04d" % (prefix, next_seq)


def create_bill(db, firm, kind, cust, lines, extra, mode, paid_txt, party_id, pro, refund_mode="return", bdate=None, manual_no=""):
    taxed = bool(firm.get("gst_on")) and kind in ("GST Invoice", "Estimate")
    inter = bool(cust.get("state")) and cust.get("state") != firm.get("state")
    cl, t = calc_lines(lines, taxed, inter, extra)
    total = t["total"]
    if str(paid_txt).strip() == "":
        received = 0.0 if mode.startswith("Credit") else total
    else:
        received = max(0.0, num(paid_txt))
    paid = min(received, total)
    refund = round(max(0.0, received - total), 2)
    due = round(total - paid, 2)
    if kind in ("Estimate", "Challan"):
        paid, due, refund = 0.0, 0.0, 0.0
    advance = 0.0
    if refund > 0 and refund_mode == "advance" and pro and cust.get("name"):
        advance, refund = refund, 0.0

    prefix, next_seq, _ = get_next_bill_info(db, firm, kind)
    seq, no = parse_invoice_input(manual_no, prefix, next_seq)

    if db.val("SELECT 1 FROM bills WHERE firm_id=? AND kind=? AND no=?", (firm["id"], kind, no)):
        raise ValueError(tr("err_dup_no", no))

    today = bdate or date.today().isoformat()
    if pro and kind in ("GST Invoice", "Cash Memo") and cust.get("name") and not party_id and (due > 0 or advance > 0):
        ex = db.row("SELECT id FROM parties WHERE name=? AND phone=?", (cust["name"], cust.get("phone", "")))
        party_id = ex["id"] if ex else db.x(
            "INSERT INTO parties(name,phone,gstin,address,state,kind) VALUES(?,?,?,?,?,'Customer')",
            (cust["name"], cust.get("phone", ""), cust.get("gstin", ""), cust.get("addr", ""), cust.get("state", "")))
    cur = db.c.execute(
        "INSERT INTO bills(firm_id,kind,seq,no,d,cname,cphone,cgstin,caddr,cstate,party_id,sub,taxable,cgst,sgst,"
        "igst,extra,roundoff,total,mode,paid,due,firm_json,refund) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (firm["id"], kind, seq, no, today, cust.get("name", ""), cust.get("phone", ""), cust.get("gstin", ""),
         cust.get("addr", ""), cust.get("state", ""), party_id, t["sub"], t["taxable"], t["cgst"], t["sgst"],
         t["igst"], extra, t["roundoff"], total, mode, paid, due, json.dumps(firm), refund))
    bid = cur.lastrowid
    for l in cl:
        db.c.execute(
            "INSERT INTO bill_items(bill_id,item_id,name,hsn,qty,unit,rate,disc,gst,warranty,serial,taxable,tax,"
            "amount) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (bid, l.get("item_id"), l["name"], l.get("hsn", ""), l["qty"], l.get("unit", ""), l["rate"], l["disc"],
             l["gst"], l.get("warranty", 0), l.get("serial", ""), l["taxable"], l["tax"], l["amount"]))
        if l.get("item_id") and kind != "Estimate":
            db.c.execute("UPDATE items SET stock=stock-? WHERE id=?", (l["qty"], l["item_id"]))
    if paid > 0:
        db.c.execute("INSERT INTO payments(bill_id,d,amount,mode,note) VALUES(?,?,?,?,?)",
                     (bid, today, paid, "Cash" if mode.startswith("Credit") else mode, "At time of billing"))
    if party_id and kind in ("GST Invoice", "Cash Memo"):
        sync_ledger(db, bid)
    if party_id and advance > 0:
        db.c.execute("INSERT INTO ledger(party_id,d,kind,amount,note,bill_id) VALUES(?,?,?,?,?,NULL)",
                     (party_id, today, "Jama", advance, "Advance - Bill " + no))
    db.c.execute("INSERT OR REPLACE INTO kv(k,v) VALUES(?,?)", ("bills_made", str(bills_made(db) + 1)))
    db.c.commit()
    return bid, no


SALE = ("GST Invoice", "Cash Memo")


def recompute(db, bid):
    b = db.row("SELECT * FROM bills WHERE id=?", (bid,))
    if not b or b["kind"] not in SALE:
        return
    net = round(db.val("SELECT COALESCE(SUM(amount),0) FROM payments WHERE bill_id=?", (bid,)) or 0, 2)
    paid = min(net, b["total"])
    due = round(b["total"] - paid, 2)
    refund = round(net - b["total"], 2) if net > b["total"] + 0.005 else (b["refund"] or 0)
    db.c.execute("UPDATE bills SET paid=?, due=?, refund=? WHERE id=?", (paid, due, refund, bid))


def sync_ledger(db, bid):
    b = db.row("SELECT * FROM bills WHERE id=?", (bid,))
    db.c.execute("DELETE FROM ledger WHERE bill_id=?", (bid,))
    if not b or not b["party_id"] or b["kind"] not in SALE:
        return
    db.c.execute("INSERT INTO ledger(party_id,d,kind,amount,note,bill_id) VALUES(?,?,?,?,?,?)",
                 (b["party_id"], b["d"], "Bill", b["total"], "Bill " + b["no"], bid))
    for p in db.q("SELECT * FROM payments WHERE bill_id=? ORDER BY id", (bid,)):
        db.c.execute("INSERT INTO ledger(party_id,d,kind,amount,note,bill_id) VALUES(?,?,?,?,?,?)",
                     (b["party_id"], p["d"], "Jama", p["amount"], "Payment - " + b["no"], bid))


def add_payment(db, bid, amount, mode="Cash", note="", pdate=None):
    b = db.row("SELECT * FROM bills WHERE id=?", (bid,))
    if not b or b["kind"] not in SALE:
        return "Payment cannot be recorded on this bill type." if LANG == "en" else "इस बिल पर भुगतान दर्ज नहीं किया जा सकता।"
    amount = round(num(amount), 2)
    if amount <= 0:
        return "Enter an amount greater than 0." if LANG == "en" else "0 से अधिक राशि दर्ज करें।"
    if amount > b["due"] + 0.005:
        return ("Remaining balance is only Rs %.2f." % b["due"]) if LANG == "en" else ("शेष बकाया केवल रु. %.2f है।" % b["due"])
    db.c.execute("INSERT INTO payments(bill_id,d,amount,mode,note) VALUES(?,?,?,?,?)",
                 (bid, pdate or date.today().isoformat(), amount, mode, note))
    recompute(db, bid)
    sync_ledger(db, bid)
    db.c.commit()
    return None


def delete_payment(db, pid):
    p = db.row("SELECT * FROM payments WHERE id=?", (pid,))
    if not p:
        return
    db.c.execute("DELETE FROM payments WHERE id=?", (pid,))
    recompute(db, p["bill_id"])
    sync_ledger(db, p["bill_id"])
    db.c.commit()


def update_bill(db, bid, cust, lines, extra, mode, pro, bdate=None, manual_no=""):
    b = db.row("SELECT * FROM bills WHERE id=?", (bid,))
    if not b:
        return
    firm, kind = json.loads(b["firm_json"]), b["kind"]
    taxed = bool(firm.get("gst_on")) and kind in ("GST Invoice", "Estimate")
    inter = bool(cust.get("state")) and cust.get("state") != firm.get("state")
    cl, t = calc_lines(lines, taxed, inter, extra)

    prefix = {"GST Invoice": firm.get("prefix") or "INV", "Cash Memo": "CM", "Estimate": "EST", "Challan": "DC"}[kind]
    if manual_no and manual_no.strip() != b["no"]:
        seq, no = parse_invoice_input(manual_no, prefix, b["seq"])
        if db.val("SELECT 1 FROM bills WHERE firm_id=? AND kind=? AND no=? AND id<>?", (firm["id"], kind, no, bid)):
            raise ValueError(tr("err_dup_no", no))
    else:
        seq, no = b["seq"], b["no"]

    if kind != "Estimate":
        for it in db.q("SELECT item_id,qty FROM bill_items WHERE bill_id=? AND item_id IS NOT NULL", (bid,)):
            db.c.execute("UPDATE items SET stock=stock+? WHERE id=?", (it["qty"], it["item_id"]))
    db.c.execute("DELETE FROM bill_items WHERE bill_id=?", (bid,))
    for l in cl:
        db.c.execute(
            "INSERT INTO bill_items(bill_id,item_id,name,hsn,qty,unit,rate,disc,gst,warranty,serial,taxable,tax,"
            "amount) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (bid, l.get("item_id"), l["name"], l.get("hsn", ""), l["qty"], l.get("unit", ""), l["rate"], l["disc"],
             l["gst"], l.get("warranty", 0), l.get("serial", ""), l["taxable"], l["tax"], l["amount"]))
        if l.get("item_id") and kind != "Estimate":
            db.c.execute("UPDATE items SET stock=stock-? WHERE id=?", (l["qty"], l["item_id"]))
    db.c.execute(
        "UPDATE bills SET seq=?,no=?,cname=?,cphone=?,cgstin=?,caddr=?,cstate=?,sub=?,taxable=?,cgst=?,sgst=?,igst=?,extra=?,"
        "roundoff=?,total=?,mode=?,refund=0 WHERE id=?",
        (seq, no, cust.get("name", ""), cust.get("phone", ""), cust.get("gstin", ""), cust.get("addr", ""),
         cust.get("state", ""), t["sub"], t["taxable"], t["cgst"], t["sgst"], t["igst"], extra, t["roundoff"],
         t["total"], mode, bid))
    if bdate:
        db.c.execute("UPDATE bills SET d=? WHERE id=?", (bdate, bid))
        db.c.execute("UPDATE payments SET d=? WHERE bill_id=? AND note IN ('At time of billing', 'Bill ke waqt')", (bdate, bid))
    if kind in ("Estimate", "Challan"):
        db.c.execute("UPDATE bills SET paid=0, due=0 WHERE id=?", (bid,))
    else:
        recompute(db, bid)
    nb = db.row("SELECT * FROM bills WHERE id=?", (bid,))
    if pro and kind in SALE and cust.get("name") and not nb["party_id"] and nb["due"] > 0:
        ex = db.row("SELECT id FROM parties WHERE name=? AND phone=?", (cust["name"], cust.get("phone", "")))
        pid = ex["id"] if ex else db.x(
            "INSERT INTO parties(name,phone,gstin,address,state,kind) VALUES(?,?,?,?,?,'Customer')",
            (cust["name"], cust.get("phone", ""), cust.get("gstin", ""), cust.get("addr", ""), cust.get("state", "")))
        db.c.execute("UPDATE bills SET party_id=? WHERE id=?", (pid, bid))
    sync_ledger(db, bid)
    db.c.commit()


def delete_bill(db, bid):
    b = db.row("SELECT kind FROM bills WHERE id=?", (bid,))
    if b and b["kind"] != "Estimate":
        for it in db.q("SELECT item_id,qty FROM bill_items WHERE bill_id=? AND item_id IS NOT NULL", (bid,)):
            db.c.execute("UPDATE items SET stock=stock+? WHERE id=?", (it["qty"], it["item_id"]))
    db.c.execute("DELETE FROM ledger WHERE bill_id=?", (bid,))
    db.c.execute("DELETE FROM payments WHERE bill_id=?", (bid,))
    db.c.execute("DELETE FROM bill_items WHERE bill_id=?", (bid,))
    db.c.execute("DELETE FROM bills WHERE id=?", (bid,))
    db.c.commit()


def _today_safe(db):
    t = date.today()
    try:
        last = date.fromisoformat(db.get("last_run") or "2000-01-01")
    except Exception:
        last = date(2000, 1, 1)
    if last > t:
        t = last
    else:
        db.set("last_run", t.isoformat())
    return t


def trial_status(db):
    """Returns (is_trial_active, trial_end_date, days_left)."""
    if FREE_TRIAL_DAYS <= 0:
        return False, None, 0
    now_d = _today_safe(db)
    raw_start = db.get("trial_start")
    if not raw_start:
        start_d = now_d
        db.set("trial_start", start_d.isoformat())
    else:
        try:
            start_d = date.fromisoformat(raw_start)
        except Exception:
            start_d = now_d
            db.set("trial_start", start_d.isoformat())
    end_d = start_d + timedelta(days=FREE_TRIAL_DAYS)
    left = (end_d - now_d).days
    return left > 0, end_d, max(left, 0)


def has_paid_license(db):
    k = db.get("key")
    if not k or not check_key(k):
        return False, None, 0
    try:
        exp = date.fromisoformat(db.get("key_exp") or "")
    except Exception:
        return False, None, 0
    left = (exp - _today_safe(db)).days
    return left >= 0, exp, max(left, 0)


def license_status(db):
    paid_ok, exp, left = has_paid_license(db)
    if paid_ok:
        return True, exp, left
    t_ok, t_exp, t_left = trial_status(db)
    if t_ok:
        return True, t_exp, t_left
    return False, exp, 0


def activate_license(db, key):
    k = norm_key(key)
    if not check_key(k):
        return ("Invalid access key.\nEntered: %s\nFormat: VPRO-XXXX-XXXX-XXXX" % (k or "(empty)")) if LANG == "en" else (
            "यह कुंजी सही नहीं है।\nदर्ज कुंजी: %s\nप्रारूप: VPRO-XXXX-XXXX-XXXX" % (k or "(खाली)"))
    used = [x for x in (db.get("used_keys") or "").split(",") if x]
    if k in used and k not in TEST_KEYS:
        return "This key has already been used. Please obtain a new key." if LANG == "en" else "यह कुंजी पहले ही उपयोग हो चुकी है। कृपया नई कुंजी प्राप्त करें।"
    if not online_verify(k):
        return "Key verification failed (revoked)." if LANG == "en" else "कुंजी सत्यापित नहीं हो सकी।"
    active, exp, left = has_paid_license(db)
    base = _today_safe(db)
    if active and exp and exp > base:
        base = exp
    db.set("key", k)
    db.set("key_exp", add_months(base, LICENSE_MONTHS).isoformat())
    if k not in used:
        used.append(k)
    db.set("used_keys", ",".join(used))
    return None


def bills_made(db):
    try:
        n = int(db.get("bills_made", 0) or 0)
    except Exception:
        n = 0
    return max(n, db.val("SELECT COUNT(*) FROM bills") or 0)


def period_range(name):
    t = date.today()
    if name == "This Month":
        return t.replace(day=1).isoformat(), t.isoformat()
    if name == "Last Month":
        e = t.replace(day=1) - timedelta(days=1)
        return e.replace(day=1).isoformat(), e.isoformat()
    if name == "This Year":
        return t.replace(month=1, day=1).isoformat(), t.isoformat()
    return "2000-01-01", "2999-12-31"


def gst_report(db, firm_id, d1, d2):
    base = "FROM bill_items bi JOIN bills b ON b.id=bi.bill_id WHERE b.firm_id=? AND b.kind='GST Invoice' " \
           "AND b.d BETWEEN ? AND ?"
    a = (firm_id, d1, d2)
    rep = {}
    rep["b2b"] = db.q("SELECT no,d,cgstin,cname,cstate,taxable,cgst,sgst,igst,total FROM bills WHERE firm_id=? AND "
                      "kind='GST Invoice' AND d BETWEEN ? AND ? AND cgstin<>'' ORDER BY d,id", a)
    rep["b2c"] = db.row("SELECT COUNT(*) n, COALESCE(SUM(taxable),0) taxable, COALESCE(SUM(cgst+sgst+igst),0) tax, "
                        "COALESCE(SUM(total),0) total FROM bills WHERE firm_id=? AND kind='GST Invoice' AND d "
                        "BETWEEN ? AND ? AND cgstin=''", a)
    rep["rates"] = db.q("SELECT bi.gst gst, SUM(bi.taxable) taxable, SUM(bi.tax) tax, "
                        "SUM(CASE WHEN b.igst>0 THEN bi.tax ELSE 0 END) igst " + base + " GROUP BY bi.gst ORDER BY bi.gst", a)
    rep["hsn"] = db.q("SELECT bi.hsn hsn, bi.gst gst, SUM(bi.qty) qty, SUM(bi.taxable) taxable, SUM(bi.tax) tax, "
                      "SUM(bi.amount) amount " + base + " GROUP BY bi.hsn, bi.gst ORDER BY bi.hsn", a)
    return rep


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return path


def export_all(db, firm_id, d1, d2, folder):
    os.makedirs(folder, exist_ok=True)
    rep = gst_report(db, firm_id, d1, d2)
    st = datetime.now().strftime("%Y%m%d_%H%M")
    files = []

    def put(name, header, rows):
        files.append(write_csv(os.path.join(folder, "%s_%s.csv" % (name, st)), header, rows))

    put("bills", ["No", "Date", "Type", "Customer", "Phone", "GSTIN", "Taxable", "CGST", "SGST", "IGST", "Total",
                  "Mode", "Paid", "Due"],
        [[b["no"], b["d"], b["kind"], b["cname"], b["cphone"], b["cgstin"], b["taxable"], b["cgst"], b["sgst"],
          b["igst"], b["total"], b["mode"], b["paid"], b["due"]]
         for b in db.q("SELECT * FROM bills WHERE firm_id=? AND d BETWEEN ? AND ? ORDER BY d,id", (firm_id, d1, d2))])
    put("gstr1_b2b", ["Invoice", "Date", "GSTIN", "Party", "State", "Taxable", "CGST", "SGST", "IGST", "Total"],
        [[r["no"], r["d"], r["cgstin"], r["cname"], r["cstate"], r["taxable"], r["cgst"], r["sgst"], r["igst"],
          r["total"]] for r in rep["b2b"]])
    put("gstr1_rate_summary", ["GST%", "Taxable", "Tax", "IGST part"],
        [[r["gst"], r["taxable"], r["tax"], r["igst"]] for r in rep["rates"]])
    put("hsn_summary", ["HSN", "GST%", "Qty", "Taxable", "Tax", "Amount"],
        [[r["hsn"], r["gst"], r["qty"], r["taxable"], r["tax"], r["amount"]] for r in rep["hsn"]])
    put("inventory", ["Item", "HSN", "Unit", "Buy", "Sale", "GST%", "Warranty(M)", "Stock", "LowAlert"],
        [[i["name"], i["hsn"], i["unit"], i["buy"], i["sale"], i["gst"], i["warranty"], i["stock"], i["low"]]
         for i in db.q("SELECT * FROM items ORDER BY name")])
    put("parties", ["Name", "Phone", "GSTIN", "Type", "Balance"],
        [[p["name"], p["phone"], p["gstin"], p["kind"], p["bal"]] for p in party_balances(db)])
    put("expenses", ["Date", "Title", "Amount", "Note"],
        [[e["d"], e["title"], e["amount"], e["note"]] for e in
         db.q("SELECT * FROM expenses WHERE d BETWEEN ? AND ? ORDER BY d", (d1, d2))])
    return files


def party_balances(db):
    return db.q("SELECT p.*, COALESCE(SUM(CASE WHEN l.kind='Jama' THEN -l.amount ELSE l.amount END),0) bal "
                "FROM parties p LEFT JOIN ledger l ON l.party_id=p.id GROUP BY p.id ORDER BY p.name")


def bill_text(bill, lines, firm, pays=None):
    gstmode = bool(firm.get("gst_on")) and bill["kind"] in ("GST Invoice", "Estimate")
    inter = (bill["igst"] or 0) > 0
    title = {"GST Invoice": "TAX INVOICE", "Cash Memo": "CASH MEMO", "Estimate": "ESTIMATE",
             "Challan": "DELIVERY CHALLAN"}[bill["kind"]]
    o = [firm["name"]]
    if firm.get("address"):
        o.append(firm["address"])
    if firm.get("phone"):
        o.append("Ph: " + firm["phone"])
    if firm.get("gst_on") and firm.get("gstin"):
        o.append("GSTIN: " + firm["gstin"])
    o += ["------------------------", title, "No: %s   Date: %s" % (bill["no"], bill["d"])]
    if bill.get("cname"):
        o.append("Customer: " + bill["cname"])
    o.append("------------------------")
    for i, l in enumerate(lines, 1):
        t = "%d. %s\n   %s %s x %.2f" % (i, l["name"], fmt(l["qty"]), l.get("unit", ""), l["rate"])
        if l["disc"]:
            t += " (-%s%%)" % fmt(l["disc"])
        if gstmode and l["gst"]:
            t += " +GST %s%%" % fmt(l["gst"])
        t += " = %.2f" % l["amount"]
        if l.get("serial"):
            t += "\n   S/N: " + l["serial"]
        if l.get("warranty"):
            t += "\n   Warranty: %d Months" % int(l["warranty"])
        o.append(t)
    o.append("------------------------")
    if gstmode:
        o.append("Taxable: %.2f" % bill["taxable"])
        o.append(("IGST: %.2f" % bill["igst"]) if inter else ("CGST: %.2f  SGST: %.2f" % (bill["cgst"], bill["sgst"])))
    if bill["extra"]:
        o.append("Extra: %.2f" % bill["extra"])
    o.append("TOTAL: Rs %.2f" % bill["total"])
    if bill["kind"] in ("GST Invoice", "Cash Memo"):
        if pays:
            o.append("Payment Record:")
            for p in pays:
                o.append("  %s  %s  %.2f" % (p["d"], p["mode"], p["amount"]))
        o.append("Total Received: %.2f" % bill["paid"])
        if bill["due"]:
            o.append("BALANCE DUE: Rs %.2f" % bill["due"])
        if bill.get("refund"):
            o.append("Change Returned: %.2f" % bill["refund"])
    o.append(inr_words(bill["total"]))
    if firm.get("upi"):
        o.append("UPI: " + firm["upi"])
    o.append(firm.get("terms") or "Thank you! Visit again.")
    return "\n".join(o)


def bill_html(bill, lines, firm, pays=None, thermal=False):
    from html import escape
    H = lambda x: escape(str(x if x is not None else ""))
    gstmode = bool(firm.get("gst_on")) and bill["kind"] in ("GST Invoice", "Estimate")
    inter = (bill["igst"] or 0) > 0
    sale = bill["kind"] in ("GST Invoice", "Cash Memo")
    title = {"GST Invoice": "TAX INVOICE", "Cash Memo": "CASH MEMO / BILL OF SUPPLY",
             "Estimate": "ESTIMATE / QUOTATION", "Challan": "DELIVERY CHALLAN"}[bill["kind"]]
    page_css = "@page{size:80mm auto;margin:2mm}" if thermal else "@page{size:A4 portrait;margin:8mm}"
    body_w = "width:76mm;margin:0 auto;" if thermal else "width:100%;max-width:100%;margin:0;"
    css = (
        "%s"
        "*{box-sizing:border-box}"
        "html,body{margin:0;padding:0;font-family:sans-serif;font-size:%s;color:#111;%s}"
        ".wrap{padding:6px;width:100%%}"
        "table{border-collapse:collapse;width:100%%}"
        "td,th{border:1px solid #333;padding:4px 6px;vertical-align:top}"
        "th{background:#e8e8ee}.r{text-align:right}.c{text-align:center}"
        "h2{margin:0 0 2px 0;text-align:center;font-size:%s}"
        ".t{background:#eef;text-align:center;font-weight:bold;font-size:%s;padding:6px;border:1px solid #333;margin:6px 0}"
        ".s{font-size:10px;color:#444}.due{color:#b00;font-weight:bold;font-size:14px}.ok{color:#080;font-weight:bold}"
        "@media print{body{-webkit-print-color-adjust:exact;print-color-adjust:exact}}"
    ) % (page_css, "11px" if thermal else "12px", body_w, "15px" if thermal else "20px", "12px" if thermal else "14px")

    o = ["<!DOCTYPE html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><style>", css, "</style></head><body><div class='wrap'>"]
    o.append("<h2>%s</h2>" % H(firm["name"]))
    if firm.get("address"):
        o.append("<div class='c s'>%s</div>" % H(firm["address"]))
    info = []
    if firm.get("phone"):
        info.append("Ph: " + firm["phone"])
    if firm.get("gst_on") and firm.get("gstin"):
        info.append("GSTIN: " + firm["gstin"])
    if info:
        o.append("<div class='c s'>%s</div>" % H("   ".join(info)))
    o.append("<div class='t'>%s</div>" % title)
    left = "<b>Bill To:</b> %s" % H(bill.get("cname") or "Cash Customer")
    for k, lbl in (("cphone", "Phone"), ("cgstin", "GSTIN"), ("caddr", "Address")):
        if bill.get(k):
            left += "<br>%s: %s" % (lbl, H(bill[k]))
    right = "<b>No:</b> %s<br><b>Date:</b> %s" % (H(bill["no"]), H(bill["d"]))
    if bill.get("cstate") and gstmode:
        right += "<br>Place of Supply: %s" % H(bill["cstate"])
    o.append("<table><tr><td width='60%%'>" + left + "</td><td>" + right + "</td></tr></table><br>")
    hdr = ["Item", "Qty", "Rate", "Amount"] if thermal else ["#", "Item", "HSN", "Qty", "Rate", "Disc%", "GST%", "Amount"]
    o.append("<table><tr>" + "".join("<th>%s</th>" % h for h in hdr) + "</tr>")
    for i, l in enumerate(lines, 1):
        ex = []
        if l.get("serial"):
            ex.append("S/N: " + l["serial"])
        if l.get("warranty"):
            try:
                till = add_months(date.fromisoformat(bill["d"]), int(l["warranty"])).strftime("%d-%m-%Y")
            except Exception:
                till = "-"
            ex.append("Warranty %d M (till %s)" % (int(l["warranty"]), till))
        name = H(l["name"]) + (("<br><span class='s'>%s</span>" % H(" | ".join(ex))) if ex else "")
        qty = "%s %s" % (fmt(l["qty"]), H(l.get("unit", "")))
        if thermal:
            cells = [name, qty, "%.2f" % l["rate"], "%.2f" % l["amount"]]
            cls = ["", "c", "r", "r"]
        else:
            cells = [str(i), name, H(l.get("hsn", "")), qty, "%.2f" % l["rate"], fmt(l["disc"]),
                     fmt(l["gst"]) if gstmode else "-", "%.2f" % l["amount"]]
            cls = ["c", "", "", "c", "r", "c", "c", "r"]
        o.append("<tr>" + "".join("<td class='%s'>%s</td>" % (c, v) for c, v in zip(cls, cells)) + "</tr>")
    o.append("</table><br>")
    rows = []
    if gstmode:
        rows.append(("Taxable Value", "%.2f" % bill["taxable"]))
        if inter:
            rows.append(("IGST", "%.2f" % bill["igst"]))
        else:
            rows.append(("CGST", "%.2f" % bill["cgst"]))
            rows.append(("SGST", "%.2f" % bill["sgst"]))
    if bill["extra"]:
        rows.append(("Extra Charges", "%.2f" % bill["extra"]))
    if bill["roundoff"]:
        rows.append(("Round Off", "%.2f" % bill["roundoff"]))
    rows.append(("<b>GRAND TOTAL</b>", "<b>Rs %.2f</b>" % bill["total"]))
    o.append("<table style='width:60%%;margin-left:auto'>" +
             "".join("<tr><td>%s</td><td class='r'>%s</td></tr>" % r for r in rows) + "</table>")
    o.append("<p class='s'><b>Amount in words:</b> %s</p>" % H(inr_words(bill["total"])))
    if sale:
        o.append("<table><tr><th colspan='4'>PAYMENT RECORD</th></tr>"
                 "<tr><th>Date</th><th>Mode</th><th>Note</th><th>Amount</th></tr>")
        for p in (pays or []):
            o.append("<tr><td>%s</td><td>%s</td><td>%s</td><td class='r'>%.2f</td></tr>" % (
                H(p["d"]), H(p["mode"]), H(p.get("note", "")), p["amount"]))
        o.append("<tr><td colspan='3' class='r'><b>Total Received</b></td><td class='r'><b>%.2f</b></td></tr>" % bill["paid"])
        if bill["due"]:
            o.append("<tr><td colspan='3' class='r due'>BALANCE DUE</td><td class='r due'>Rs %.2f</td></tr>" % bill["due"])
        else:
            o.append("<tr><td colspan='4' class='c ok'>FULLY PAID</td></tr>")
        if bill.get("refund"):
            o.append("<tr><td colspan='3' class='r'>Change Returned</td><td class='r'>%.2f</td></tr>" % bill["refund"])
        o.append("</table>")
    if firm.get("upi"):
        o.append("<p>UPI: %s</p>" % H(firm["upi"]))
    o.append("<p class='s'>%s</p>" % H(firm.get("terms") or "Thank you! Visit again."))
    o.append("<p style='text-align:right'><b>For %s</b><br><br>Authorised Signatory</p></div></body></html>" % H(firm["name"]))
    return "".join(o)


def _pdf_unicode_font(bill, lines, firm, pays):
    try:
        txt = json.dumps([bill, lines, firm, pays or []], default=str, ensure_ascii=False)
        txt.encode("latin-1")
        return None
    except UnicodeEncodeError:
        pass
    from fpdf import FPDF
    f = find_unicode_font()
    if f:
        try:
            t = FPDF()
            try:
                t.add_font("UNI", "", f, uni=True)
            except TypeError:
                t.add_font("UNI", "", f)
            return f
        except Exception:
            pass
    return None


def make_pdf(bill, lines, firm, path, thermal=False, pays=None):
    from fpdf import FPDF

    uni = _pdf_unicode_font(bill, lines, firm, pays)

    def L(s):
        s = str(s if s is not None else "")
        return s if uni else s.encode("latin-1", "replace").decode("latin-1")

    reg = {}

    def sf(style, size):
        if uni:
            if reg.get("id") != id(pdf):
                try:
                    pdf.add_font("UNI", "", uni, uni=True)
                except TypeError:
                    pdf.add_font("UNI", "", uni)
                reg["id"] = id(pdf)
            pdf.set_font("UNI", "", size)
        else:
            pdf.set_font("Arial", style, size)

    title = {"GST Invoice": "TAX INVOICE", "Cash Memo": "CASH MEMO / BILL OF SUPPLY",
             "Estimate": "ESTIMATE / QUOTATION", "Challan": "DELIVERY CHALLAN"}[bill["kind"]]
    gstmode = bool(firm.get("gst_on")) and bill["kind"] in ("GST Invoice", "Estimate")
    inter = (bill["igst"] or 0) > 0
    info = []
    if firm.get("phone"):
        info.append("Ph: " + firm["phone"])
    if firm.get("gst_on") and firm.get("gstin"):
        info.append("GSTIN: " + firm["gstin"])

    def warr(l):
        if not l.get("warranty"):
            return ""
        try:
            till = add_months(date.fromisoformat(bill["d"]), int(l["warranty"])).strftime("%d-%m-%Y")
        except Exception:
            till = ""
        return "Warranty: %d M (till %s)" % (int(l["warranty"]), till)

    if thermal:
        h = 120 + 16 * len(lines) + (12 if firm.get("address") else 0)
        pdf = FPDF("P", "mm", (80, h))
        pdf.set_margins(3, 3, 3)
        pdf.set_auto_page_break(True, 3)
        pdf.add_page()
        sf("B", 11)
        pdf.multi_cell(0, 5, L(firm["name"]), 0, "C")
        sf("", 7)
        if firm.get("address"):
            pdf.multi_cell(0, 3.5, L(firm["address"]), 0, "C")
        if info:
            pdf.multi_cell(0, 3.5, L("  ".join(info)), 0, "C")
        pdf.ln(1)
        sf("B", 9)
        pdf.cell(0, 5, title.split(" /")[0], 0, 1, "C")
        sf("", 8)
        pdf.cell(0, 4, L("No: %s   Date: %s" % (bill["no"], bill["d"])), 0, 1)
        if bill.get("cname"):
            pdf.cell(0, 4, L("Cust: " + bill["cname"]), 0, 1)
        if bill.get("cphone"):
            pdf.cell(0, 4, L("Ph: " + bill["cphone"]), 0, 1)
        pdf.cell(0, 3, "-" * 58, 0, 1)
        for l in lines:
            sf("B", 8)
            pdf.multi_cell(0, 4, L(l["name"]), 0, "L")
            sf("", 8)
            t = "%s %s x %.2f" % (fmt(l["qty"]), l.get("unit", ""), l["rate"])
            if l["disc"]:
                t += " -%s%%" % fmt(l["disc"])
            if gstmode and l["gst"]:
                t += " +%s%%" % fmt(l["gst"])
            pdf.cell(48, 4, L(t), 0, 0)
            pdf.cell(0, 4, "%.2f" % l["amount"], 0, 1, "R")
            if l.get("serial"):
                sf("I", 7)
                pdf.cell(0, 3.5, L("S/N: " + l["serial"]), 0, 1)
            if warr(l):
                sf("I", 7)
                pdf.cell(0, 3.5, L(warr(l)), 0, 1)
        sf("", 8)
        pdf.cell(0, 3, "-" * 58, 0, 1)

        def tr_row(lbl, val, bold=False):
            sf("B" if bold else "", 9 if bold else 8)
            pdf.cell(40, 4.5, L(lbl), 0, 0)
            pdf.cell(0, 4.5, val, 0, 1, "R")

        if gstmode:
            tr_row("Taxable", "%.2f" % bill["taxable"])
            if inter:
                tr_row("IGST", "%.2f" % bill["igst"])
            else:
                tr_row("CGST", "%.2f" % bill["cgst"])
                tr_row("SGST", "%.2f" % bill["sgst"])
        if bill["extra"]:
            tr_row("Extra", "%.2f" % bill["extra"])
        if bill["roundoff"]:
            tr_row("Round off", "%.2f" % bill["roundoff"])
        tr_row("TOTAL", "%.2f" % bill["total"], True)
        if bill["kind"] in ("GST Invoice", "Cash Memo"):
            tr_row("Paid (%s)" % bill["mode"].split(" /")[0], "%.2f" % bill["paid"])
            if bill["due"]:
                tr_row("Balance Due", "%.2f" % bill["due"], True)
        if bill.get("refund"):
            tr_row("Change Returned", "%.2f" % bill["refund"])
        if pays and bill["kind"] in ("GST Invoice", "Cash Memo"):
            sf("", 7)
            for p in pays:
                pdf.cell(0, 3.5, L("%s %s  %.2f" % (p["d"], p["mode"], p["amount"])), 0, 1)
        sf("I", 7)
        pdf.multi_cell(0, 3.5, L(inr_words(bill["total"])), 0, "L")
        if firm.get("upi"):
            pdf.cell(0, 4, L("UPI: " + firm["upi"]), 0, 1, "C")
        sf("", 7)
        pdf.multi_cell(0, 3.5, L(firm.get("terms") or "Thank you! Visit again."), 0, "C")
        pdf.output(path, "F")
        return path

    # ---------------- A4 ----------------
    pdf = FPDF("P", "mm", "A4")
    pdf.set_margins(10, 10, 10)
    pdf.set_auto_page_break(True, 15)
    pdf.add_page()
    sf("B", 16)
    pdf.cell(0, 8, L(firm["name"]), 0, 1, "C")
    sf("", 9)
    if firm.get("address"):
        pdf.multi_cell(0, 4.5, L(firm["address"]), 0, "C")
    if info:
        pdf.cell(0, 4.5, L("   ".join(info)), 0, 1, "C")
    pdf.ln(2)
    sf("B", 12)
    pdf.cell(0, 8, title, 1, 1, "C")
    sf("", 9)
    left = "Bill To: %s\n" % (bill.get("cname") or "Cash Customer")
    if bill.get("cphone"):
        left += "Phone: %s\n" % bill["cphone"]
    if bill.get("cgstin"):
        left += "GSTIN: %s\n" % bill["cgstin"]
    if bill.get("caddr"):
        left += "Address: %s\n" % bill["caddr"]
    right = "No: %s\nDate: %s\n" % (bill["no"], bill["d"])
    if bill.get("cstate"):
        right += "Place of Supply: %s\n" % bill["cstate"]
    y = pdf.get_y()
    pdf.set_xy(10, y)
    pdf.multi_cell(115, 5, L(left.rstrip()), 0, "L")
    y2 = pdf.get_y()
    pdf.set_xy(125, y)
    pdf.multi_cell(75, 5, L(right.rstrip()), 0, "L")
    y3 = max(y2, pdf.get_y())
    pdf.rect(10, y, 190, y3 - y)
    pdf.set_y(y3 + 2)
    W = [8, 62, 20, 16, 22, 12, 12, 38]
    sf("B", 8)
    for w, h in zip(W, ["#", "Item", "HSN/SAC", "Qty", "Rate", "Disc%", "GST%", "Amount"]):
        pdf.cell(w, 6, h, 1, 0, "C")
    pdf.ln(6)
    for i, l in enumerate(lines, 1):
        sf("", 8)
        vals = [str(i), L(l["name"])[:36], L(l.get("hsn", "")), "%s %s" % (fmt(l["qty"]), L(l.get("unit", ""))),
                "%.2f" % l["rate"], fmt(l["disc"]), fmt(l["gst"]) if gstmode else "-", "%.2f" % l["amount"]]
        for k, (w, v) in enumerate(zip(W, vals)):
            pdf.cell(w, 6, v, 1, 0, "L" if k in (1, 2) else "R" if k > 2 else "C")
        pdf.ln(6)
        extra = "  ".join(x for x in (("S/N: " + l["serial"]) if l.get("serial") else "", warr(l)) if x)
        if extra:
            sf("I", 7)
            pdf.cell(190, 4, L("     " + extra), 1, 1)
    pdf.ln(2)

    def tr_row(lbl, val, bold=False):
        sf("B" if bold else "", 10 if bold else 9)
        pdf.cell(120, 5.5, "", 0, 0)
        pdf.cell(40, 5.5, L(lbl), 0, 0)
        pdf.cell(30, 5.5, val, 0, 1, "R")

    if gstmode:
        tr_row("Taxable Value", "%.2f" % bill["taxable"])
        if inter:
            tr_row("IGST", "%.2f" % bill["igst"])
        else:
            tr_row("CGST", "%.2f" % bill["cgst"])
            tr_row("SGST", "%.2f" % bill["sgst"])
    if bill["extra"]:
        tr_row("Extra Charges", "%.2f" % bill["extra"])
    if bill["roundoff"]:
        tr_row("Round Off", "%.2f" % bill["roundoff"])
    tr_row("GRAND TOTAL", "%.2f" % bill["total"], True)
    if bill["kind"] in ("GST Invoice", "Cash Memo"):
        tr_row("Paid (%s)" % bill["mode"].split(" /")[0], "%.2f" % bill["paid"])
        if bill["due"]:
            tr_row("Balance Due", "%.2f" % bill["due"], True)
    if bill.get("refund"):
        tr_row("Change Returned", "%.2f" % bill["refund"])
    if pays and bill["kind"] in ("GST Invoice", "Cash Memo"):
        pdf.ln(1)
        sf("B", 9)
        pdf.cell(0, 5, "Payment Record", 0, 1)
        sf("", 8)
        for p in pays:
            pdf.cell(30, 4.5, L(p["d"]), 0, 0)
            pdf.cell(30, 4.5, L(p["mode"]), 0, 0)
            pdf.cell(30, 4.5, "%.2f" % p["amount"], 0, 0, "R")
            pdf.cell(0, 4.5, L("  " + (p.get("note") or "")), 0, 1)
    pdf.ln(2)
    sf("B", 9)
    pdf.multi_cell(0, 5, L("Amount in words: " + inr_words(bill["total"])), 0, "L")
    if firm.get("upi"):
        sf("", 9)
        pdf.cell(0, 5, L("Pay via UPI: " + firm["upi"]), 0, 1)
    pdf.ln(2)
    sf("", 8)
    pdf.multi_cell(0, 4, L("Terms: " + (firm.get("terms") or "Goods once sold will not be taken back.")), 0, "L")
    pdf.ln(6)
    sf("B", 9)
    pdf.cell(0, 5, L("For " + firm["name"]), 0, 1, "R")
    pdf.output(path, "F")
    return path


# =====================================================================
#  KIVY UI
# =====================================================================
os.environ.setdefault("KIVY_NO_ARGS", "1")
from kivy.config import Config
Config.set("graphics", "maxfps", "30")
Config.set("graphics", "multisamples", "0")
Config.set("kivy", "exit_on_escape", "0")
from kivy.app import App
from kivy.lang import Builder
from kivy.metrics import dp, sp
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.utils import platform, escape_markup
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle, Rectangle, Line
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.popup import Popup
from kivy.uix.modalview import ModalView
from kivy.uix.widget import Widget

PRIMARY = (.22, .19, .72, 1)
PRIMARY_DARK = (.12, .11, .34, 1)
ACCENT_TEAL = (.06, .48, .44, 1)
BG_SOFT = (.95, .96, .99, 1)
GREY = (.48, .50, .56, 1)
RED = (.78, .18, .22, 1)
GREEN = (.09, .58, .33, 1)
AMBER = (.85, .45, .08, 1)

UI_FONT = find_unicode_font()
ACTIVE_FONT_NAME = "Roboto"


def register_hindi_font(font_path):
    global UI_FONT, ACTIVE_FONT_NAME
    if not font_path or not os.path.isfile(font_path):
        return False
    try:
        LabelBase.register(
            name="Roboto",
            fn_regular=font_path,
            fn_bold=font_path,
            fn_italic=font_path,
            fn_bolditalic=font_path,
        )
        LabelBase.register(
            name="HindiFont",
            fn_regular=font_path,
            fn_bold=font_path,
            fn_italic=font_path,
            fn_bolditalic=font_path,
        )
        UI_FONT = font_path
        ACTIVE_FONT_NAME = "HindiFont"
        return True
    except Exception:
        return False


if UI_FONT:
    register_hindi_font(UI_FONT)

Builder.load_string("""
<Lbl>:
    color: .11, .13, .22, 1
    text_size: self.width, self.height
    halign: 'left'
    valign: 'middle'
    markup: True
<Btn>:
    background_normal: ''
    background_color: .22, .19, .72, 1
    color: 1, 1, 1, 1
    size_hint_y: None
    height: dp(44)
    bold: True
    markup: True
<TI>:
    multiline: False
    size_hint_y: None
    height: dp(42)
    write_tab: False
    background_color: 1, 1, 1, 1
    foreground_color: .1, .12, .2, 1
    padding: [dp(10), dp(11), dp(10), dp(6)]
""")


class Lbl(Label):
    def __init__(self, **kw):
        kw.setdefault("font_name", ACTIVE_FONT_NAME)
        super().__init__(**kw)


class Btn(Button):
    def __init__(self, **kw):
        kw.setdefault("font_name", ACTIVE_FONT_NAME)
        super().__init__(**kw)


class TI(TextInput):
    def __init__(self, **kw):
        kw.setdefault("font_name", ACTIVE_FONT_NAME)
        super().__init__(**kw)


class HindiSpinnerOption(SpinnerOption):
    def __init__(self, **kw):
        kw.setdefault("font_name", ACTIVE_FONT_NAME)
        super().__init__(**kw)


class Sp(Spinner):
    def __init__(self, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(42))
        kw.setdefault("font_name", ACTIVE_FONT_NAME)
        kw.setdefault("option_cls", HindiSpinnerOption)
        super().__init__(background_normal="", background_color=(.89, .91, .99, 1), color=(.1, .12, .28, 1), **kw)


class Panel(BoxLayout):
    def __init__(self, bg=(1, 1, 1, 1), rad=10, border_col=None, **kw):
        super().__init__(**kw)
        self._bcol = border_col
        with self.canvas.before:
            Color(*bg)
            self._r = RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(rad)])
        if border_col:
            with self.canvas.after:
                Color(*border_col)
                self._bl = Line(rounded_rectangle=(self.x, self.y, self.width, self.height, dp(rad)), width=1)
        self.bind(pos=self._u, size=self._u)

    def _u(self, *a):
        self._r.pos = self.pos
        self._r.size = self.size
        if self._bcol:
            self._bl.rounded_rectangle = (self.x, self.y, self.width, self.height, self._r.radius[0])


class Cell(Lbl):
    def __init__(self, fill=None, border=True, **kw):
        kw.setdefault("padding", (dp(4), dp(2)))
        super().__init__(**kw)
        with self.canvas.before:
            Color(*(fill or (1, 1, 1, 0)))
            self._fr = Rectangle(pos=self.pos, size=self.size)
        self._b = border
        if border:
            with self.canvas.after:
                Color(.25, .25, .35, 1)
                self._ln = Line(rectangle=(self.x, self.y, self.width, self.height), width=1)
        self.bind(pos=self._u, size=self._u)

    def _u(self, *a):
        self._fr.pos, self._fr.size = self.pos, self.size
        if self._b:
            self._ln.rectangle = (self.x, self.y, self.width, self.height)


class Sheet(Panel):
    def __init__(self, **kw):
        super().__init__(**kw)
        with self.canvas.after:
            Color(0, 0, 0, 1)
            self._sl = Line(rectangle=(self.x, self.y, self.width, self.height), width=1.2)
        self.bind(pos=self._su, size=self._su)

    def _su(self, *a):
        self._sl.rectangle = (self.x, self.y, self.width, self.height)


def card(h, bg=(1, 1, 1, 1), border_col=(.85, .87, .94, 1), **kw):
    kw.setdefault("orientation", "vertical")
    kw.setdefault("padding", dp(10))
    kw.setdefault("spacing", dp(4))
    return Panel(bg=bg, border_col=border_col, size_hint_y=None, height=dp(h), **kw)


def scroll_list(spacing=8):
    sv = ScrollView()
    g = GridLayout(cols=1, spacing=dp(spacing), size_hint_y=None, padding=dp(8))
    g.bind(minimum_height=g.setter("height"))
    sv.add_widget(g)
    return sv, g


def popup(title, content, h=300, w=.94, full=False):
    if full:
        p = Popup(title=title, content=content, size_hint=(1, 1),
                  background="", background_color=(.97, .97, 1, 1), title_color=(.1, .1, .3, 1),
                  separator_color=PRIMARY, title_font=ACTIVE_FONT_NAME)
    else:
        p = Popup(title=title, content=content, size_hint=(w, None), height=min(dp(h), Window.height * .92),
                  background="", background_color=(.97, .97, 1, 1), title_color=(.1, .1, .3, 1),
                  separator_color=PRIMARY, title_font=ACTIVE_FONT_NAME)
    p.open()
    return p


def msg(title, text, h=250):
    b = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(4))
    b.add_widget(Lbl(text=text, valign="top"))
    ok = Btn(text=tr("ok"))
    b.add_widget(ok)
    p = popup(title, b, h)
    ok.bind(on_release=p.dismiss)
    return p


def confirm(title, text, cb):
    b = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(4))
    b.add_widget(Lbl(text=text, valign="top"))
    r = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
    no = Btn(text=tr("cancel"), background_color=GREY)
    yes = Btn(text=tr("yes"), background_color=RED)
    r.add_widget(no)
    r.add_widget(yes)
    b.add_widget(r)
    p = popup(title, b, 230)
    no.bind(on_release=p.dismiss)
    yes.bind(on_release=lambda *a: (p.dismiss(), cb()))


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fdate(iso):
    try:
        return date.fromisoformat(iso).strftime("%d-%m-%Y")
    except Exception:
        return str(iso or "")


def pick_date(initial, cb, allow_clear=False):
    t = date.today()
    try:
        d = date.fromisoformat(initial)
    except Exception:
        d = t
    box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(4))
    box.add_widget(Lbl(text=tr("select_date"), size_hint_y=None, height=dp(24)))
    r = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
    ds = Sp(text=str(d.day), values=[str(i) for i in range(1, 32)], size_hint_x=.28)
    ms = Sp(text=MONTHS[d.month - 1], values=MONTHS, size_hint_x=.36)
    ys = Sp(text=str(d.year), values=[str(y) for y in range(min(d.year, t.year - 5), max(d.year, t.year + 2) + 1)],
            size_hint_x=.36)
    for x in (ds, ms, ys):
        r.add_widget(x)
    box.add_widget(r)
    q = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
    b1 = Btn(text=tr("today"), background_color=ACCENT_TEAL)
    b2 = Btn(text=tr("yesterday"), background_color=ACCENT_TEAL)
    q.add_widget(b1)
    q.add_widget(b2)
    box.add_widget(q)
    ok = Btn(text=tr("ok"), background_color=GREEN)
    box.add_widget(ok)
    if allow_clear:
        cl = Btn(text=tr("clear_date"), background_color=RED)
        box.add_widget(cl)
    cn = Btn(text=tr("cancel"), background_color=GREY)
    box.add_widget(cn)
    p = popup("Date", box, 420)

    def done(dt):
        p.dismiss()
        cb(dt.isoformat() if dt else "")

    def pick(*a):
        y, m = int(ys.text), MONTHS.index(ms.text) + 1
        done(date(y, m, min(int(ds.text), calendar.monthrange(y, m)[1])))

    ok.bind(on_release=pick)
    b1.bind(on_release=lambda *a: done(t))
    b2.bind(on_release=lambda *a: done(t - timedelta(days=1)))
    if allow_clear:
        cl.bind(on_release=lambda *a: done(None))
    cn.bind(on_release=p.dismiss)


class DateField(Btn):
    def __init__(self, value="", on_change=None, empty_text="", allow_clear=False, **kw):
        kw.setdefault("height", dp(42))
        super().__init__(background_color=(.89, .91, .99, 1), color=(.1, .12, .28, 1), bold=False, **kw)
        self.value = value or ""
        self.on_change = on_change
        self.empty_text = empty_text or tr("from_date")
        self.allow_clear = allow_clear
        self._show()
        self.bind(on_release=lambda *a: pick_date(self.value, lambda v: self.set(v, True), self.allow_clear))

    def _show(self):
        self.text = ("Date:  " + fdate(self.value)) if self.value else self.empty_text

    def set(self, v, notify=False):
        self.value = v or ""
        self._show()
        if notify and self.on_change:
            self.on_change(self.value)


def form(title, fields, on_ok, init=None, ok_text=None):
    ok_text = ok_text or tr("save")
    init = init or {}
    sv, g = scroll_list(4)
    w = {}
    for f in fields:
        key, label, typ = f[0], f[1], f[2]
        opts = f[3] if len(f) > 3 else None
        g.add_widget(Lbl(text=label, size_hint_y=None, height=dp(20), font_size=sp(12)))
        val = init.get(key, "")
        if typ == "spin":
            x = Sp(text=str(val) if val not in ("", None) else opts[0], values=opts)
        elif typ == "date":
            x = DateField(value=val or date.today().isoformat())
        else:
            x = TI(text="" if val in (None, "") else (fmt(val) if typ == "num" and not isinstance(val, str) else str(val)),
                   input_filter="float" if typ == "num" else None)
        g.add_widget(x)
        w[key] = x
    box = BoxLayout(orientation="vertical", spacing=dp(6))
    box.add_widget(sv)
    r = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
    c = Btn(text=tr("cancel"), background_color=GREY)
    ok = Btn(text=ok_text)
    r.add_widget(c)
    r.add_widget(ok)
    box.add_widget(r)
    p = popup(title, box, 640)
    c.bind(on_release=p.dismiss)

    def go(*a):
        data = {k: (x.text.strip() if isinstance(x, TextInput) else (x.value if isinstance(x, DateField) else x.text))
                for k, x in w.items()}
        if on_ok(data) is not False:
            p.dismiss()

    ok.bind(on_release=go)
    return p


def _android_activity():
    from jnius import autoclass
    PA = autoclass("org.kivy.android.PythonActivity")
    return PA.mActivity


def open_url(url):
    try:
        if platform == "android":
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            it = Intent(Intent.ACTION_VIEW, Uri.parse(url))
            it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            _android_activity().startActivity(it)
        else:
            webbrowser.open(url)
    except Exception as e:
        msg("Error", str(e))


def open_file(path, mime="application/pdf", share=False):
    if not path or not os.path.exists(path):
        msg("File Error", "File not found:\n%s" % (path or ""))
        return
    if platform == "android":
        try:
            from jnius import autoclass, cast
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            File = autoclass("java.io.File")
            StrictMode = autoclass("android.os.StrictMode")
            Builder_ = autoclass("android.os.StrictMode$VmPolicy$Builder")
            StrictMode.setVmPolicy(Builder_().build())
            act = _android_activity()
            uri = Uri.fromFile(File(path))
            if share:
                it = Intent(Intent.ACTION_SEND)
                it.setType(mime)
                it.putExtra(Intent.EXTRA_STREAM, cast("android.os.Parcelable", uri))
                it.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK)
                chooser = Intent.createChooser(it, tr("share_btn"))
                chooser.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
                act.startActivity(chooser)
            else:
                it = Intent(Intent.ACTION_VIEW)
                it.setDataAndType(uri, mime)
                it.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK)
                act.startActivity(it)
        except Exception as e:
            msg("Share / Open Error", "Saved at:\n%s\n\nError: %s" % (path, e), 320)
    else:
        try:
            webbrowser.open("file://" + os.path.abspath(path))
        except Exception as e:
            msg("File Saved", "File saved at:\n%s\n(%s)" % (path, e), 300)


def share_text(text):
    if platform == "android":
        try:
            from jnius import autoclass
            Intent = autoclass("android.content.Intent")
            act = _android_activity()
            it = Intent(Intent.ACTION_SEND)
            it.setType("text/plain")
            it.putExtra(Intent.EXTRA_TEXT, str(text))
            it.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            chooser = Intent.createChooser(it, tr("share_btn"))
            chooser.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            act.startActivity(chooser)
        except Exception as e:
            msg("Share Text", str(text) + "\n\n(Share intent error: %s)" % e, 520)
    else:
        try:
            from kivy.core.clipboard import Clipboard
            Clipboard.copy(str(text))
        except Exception:
            pass
        msg("Bill Text (Copied)", text, 520)


def android_print(html, job):
    if platform != "android":
        p = os.path.join(out_dir(), "print_preview.html")
        with open(p, "w", encoding="utf-8") as f:
            f.write(html)
        webbrowser.open("file://" + p)
        return
    from jnius import autoclass, cast
    from android.runnable import run_on_ui_thread
    WebView = autoclass("android.webkit.WebView")
    Context = autoclass("android.content.Context")
    act = _android_activity()
    hold = {}

    @run_on_ui_thread
    def make():
        wv = WebView(act)
        wv.getSettings().setUseWideViewPort(True)
        wv.getSettings().setLoadWithOverviewMode(True)
        wv.loadDataWithBaseURL(None, html, "text/html", "utf-8", None)
        hold["wv"] = wv

    @run_on_ui_thread
    def go():
        pm = cast("android.print.PrintManager", act.getSystemService(Context.PRINT_SERVICE))
        pm.print(job, hold["wv"].createPrintDocumentAdapter(job), None)

    make()
    Clock.schedule_once(lambda dt: go(), 1.5)


def out_dir():
    """Returns internal memory Download folder (VyaparBill subfolder) with safe fallback."""
    cands = []
    if platform == "android":
        cands.extend([
            "/storage/emulated/0/Download/VyaparBill",
            "/storage/emulated/0/Download",
        ])
    else:
        home_dl = os.path.join(os.path.expanduser("~"), "Downloads", "VyaparBill")
        cands.append(home_dl)
    app = App.get_running_app()
    fallback_base = app.user_data_dir if (app and getattr(app, "user_data_dir", None)) else _APP_DIR
    cands.append(os.path.join(fallback_base, "exports"))
    for c in cands:
        try:
            os.makedirs(c, exist_ok=True)
            t = os.path.join(c, ".t")
            with open(t, "w") as fp:
                fp.write("ok")
            os.remove(t)
            return c
        except Exception:
            continue
    return cands[-1]


# ---------------------------------------------------------------- Dashboard
class BarChart(Widget):
    def __init__(self, a, b, **kw):
        super().__init__(**kw)
        self.a, self.b = a, b
        self.bind(pos=self.draw, size=self.draw)

    def draw(self, *x):
        self.canvas.clear()
        mx = max(self.a + self.b + [1])
        slot = self.width / len(self.a)
        with self.canvas:
            for i in range(len(self.a)):
                x0 = self.x + i * slot
                Color(*PRIMARY)
                Rectangle(pos=(x0 + slot * .1, self.y), size=(slot * .38, max(1, self.height * self.a[i] / mx)))
                Color(.9, .3, .3, 1)
                Rectangle(pos=(x0 + slot * .52, self.y), size=(slot * .38, max(1, self.height * self.b[i] / mx)))


class DashScreen(BoxLayout):
    def __init__(self, app, **kw):
        super().__init__(orientation="vertical", **kw)
        db, fid = app.db, app.firm_id
        today = date.today()
        m1 = today.replace(day=1).isoformat()
        ssum = lambda a, b: db.val("SELECT COALESCE(SUM(total),0) FROM bills WHERE firm_id=? AND kind IN %s AND d "
                                   "BETWEEN ? AND ?" % SALE_KINDS, (fid, a, b))
        sv, g = scroll_list(8)
        self.add_widget(sv)
        nb = bills_made(db)
        paid_ok, _p_exp, _p_left = has_paid_license(db)
        trial_ok, _t_exp, trial_left = trial_status(db)

        if not paid_ok and trial_ok:
            tp = Panel(bg=(.86, .98, .95, 1), border_col=(.1, .65, .55, 1), orientation="vertical",
                       size_hint_y=None, height=dp(122), padding=dp(10), spacing=dp(5))
            tp.add_widget(Lbl(text=tr("trial_banner", trial_left, PRO_PRICE_TEXT), font_size=sp(13)))
            tb = Btn(text=tr("upgrade_btn"), background_color=ACCENT_TEAL)
            tb.bind(on_release=lambda *a: app.show("lic"))
            tp.add_widget(tb)
            g.add_widget(tp)
        elif not app.pro:
            p = Panel(bg=(1, .93, .75, 1), border_col=(.92, .65, .15, 1), orientation="vertical",
                      size_hint_y=None, height=dp(124), padding=dp(10), spacing=dp(5))
            p.add_widget(Lbl(text=tr("free_banner"), font_size=sp(13)))
            b = Btn(text=tr("upgrade_btn"), background_color=AMBER)
            b.bind(on_release=lambda *a: app.show("lic"))
            p.add_widget(b)
            g.add_widget(p)

        if paid_ok and _p_left <= 15:
            g.add_widget(Lbl(text=tr("pro_expiring", _p_left, fdate(_p_exp.isoformat())),
                             size_hint_y=None, height=dp(36), font_size=sp(13)))

        gr = GridLayout(cols=2, spacing=dp(8), size_hint_y=None, height=dp(88) * 3 + dp(16))
        exp_m = db.val("SELECT COALESCE(SUM(amount),0) FROM expenses WHERE d>=?", (m1,)) if app.pro else None
        low = db.val("SELECT COUNT(*) FROM items WHERE stock<=low AND low>0") if app.pro else None
        due = db.val("SELECT COALESCE(SUM(due),0) FROM bills WHERE firm_id=?", (fid,))
        lock = "[color=#c0392b]PRO[/color]"
        kp = [(tr("today_sale"), "Rs %.0f" % ssum(today.isoformat(), today.isoformat()), "#1b2a6b"),
              (tr("month_sale"), "Rs %.0f" % ssum(m1, today.isoformat()), "#1b2a6b"),
              (tr("total_due"), "Rs %.0f" % due, "#c0392b"),
              (tr("bills_count") if app.pro else tr("bills_free_limit"),
               str(nb) + ("" if app.pro or not FREE_BILL_LIMIT else " / %d" % FREE_BILL_LIMIT), "#1b2a6b"),
              (tr("month_exp"), ("Rs %.0f" % exp_m) if app.pro else lock, "#7e22ce"),
              (tr("low_stock"), str(low) if app.pro else lock, "#d35400")]
        for t, v, c in kp:
            k = card(80)
            k.add_widget(Lbl(text=t, font_size=sp(12), color=(.4, .42, .52, 1)))
            k.add_widget(Lbl(text="[b][color=%s]%s[/color][/b]" % (c, v), font_size=sp(20)))
            gr.add_widget(k)
        g.add_widget(gr)
        days = [today - timedelta(days=i) for i in range(6, -1, -1)]
        d0 = days[0].isoformat()
        sm = {r["d"]: r["s"] for r in db.q("SELECT d, SUM(total) s FROM bills WHERE firm_id=? AND kind IN %s AND d>=? "
                                           "GROUP BY d" % SALE_KINDS, (fid, d0))}
        em = {r["d"]: r["s"] for r in db.q("SELECT d, SUM(amount) s FROM expenses WHERE d>=? GROUP BY d", (d0,))} \
            if app.pro else {}
        a = [float(sm.get(d.isoformat(), 0)) for d in days]
        b = [float(em.get(d.isoformat(), 0)) for d in days]
        ch = card(230)
        ch.add_widget(Lbl(text=tr("last_7_days", tr("red_exp") if app.pro else ""),
                          size_hint_y=None, height=dp(24)))
        ch.add_widget(BarChart([float(x) for x in a], [float(x) for x in b]))
        lr = BoxLayout(size_hint_y=None, height=dp(36))
        for d, v in zip(days, a):
            lr.add_widget(Lbl(text="%s\n%.0f" % (d.strftime("%a"), v), font_size=sp(10), halign="center"))
        ch.add_widget(lr)
        g.add_widget(ch)
        if not paid_ok:
            e = Btn(text=tr("edit_shop"))
            e.bind(on_release=lambda *a: app.edit_firm(app.firm(), basic=True))
            g.add_widget(e)


# ---------------------------------------------------------------- Billing
class LineRow(Panel):
    def __init__(self, owner, d=None, **kw):
        super().__init__(orientation="vertical", size_hint_y=None, height=dp(250), padding=dp(8), spacing=dp(4),
                         bg=(.94, .95, 1, 1), border_col=(.82, .85, .95, 1), **kw)
        d = d or {}
        self.owner, self._lock, self.item_id = owner, False, d.get("item_id")
        self.name = TI(hint_text=tr("item_name"), text=d.get("name", ""))
        self.hsn = TI(hint_text=tr("hsn_sac"), text=d.get("hsn", ""), size_hint_x=.4)
        self.qty = TI(hint_text=tr("qty"), text=fmt(d.get("qty", 1)), input_filter="float", size_hint_x=.2)
        self.unit = Sp(text=d.get("unit", "Pcs"), values=UNITS, size_hint_x=.25)
        self.rate = TI(hint_text=tr("rate"), text=fmt(d.get("rate", "")) if d.get("rate") else "", input_filter="float")
        self.disc = TI(hint_text=tr("disc_pct"), text=fmt(d.get("disc", "")) if d.get("disc") else "", input_filter="float",
                       size_hint_x=.22)
        self.gst = Sp(text=gst_text(d.get("gst", 0)), values=GST_OPTS)
        self.war = Sp(text=war_text(d.get("warranty", 0)), values=WAR_OPTS)
        self.serial = TI(hint_text=tr("serial_no"), text=d.get("serial", ""))
        self.amt = TI(hint_text="Amount", input_filter="float")
        rm = Btn(text="X", size_hint_x=.18, background_color=RED)
        rm.bind(on_release=lambda *a: owner.remove_row(self))

        def row(*ws):
            r = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(4))
            for x in ws:
                r.add_widget(x)
            self.add_widget(r)

        row(self.name, self.hsn)
        row(self.qty, self.unit, self.rate, self.disc)
        row(self.gst, self.war)
        row(self.serial)
        row(Lbl(text=tr("amount_gst"), font_size=sp(11), size_hint_x=.28), self.amt, rm)
        for w in (self.qty, self.rate, self.disc):
            w.bind(text=self.recalc)
        for w in (self.gst, self.unit):
            w.bind(text=self.recalc)
        self.amt.bind(focus=lambda i, f: (not f) and self.amt_done())
        self.amt.bind(on_text_validate=lambda *a: self.amt_done())

    def vals(self):
        return num(self.qty.text), num(self.rate.text), num(self.disc.text), pnum(self.gst.text)

    def recalc(self, *a):
        if self._lock:
            return
        q, r, d, g = self.vals()
        g = g if self.owner.taxed() else 0
        self._lock = True
        self.amt.text = "%.2f" % (q * r * (1 - d / 100.0) * (1 + g / 100.0))
        self._lock = False
        self.owner.totals()

    def amt_done(self):
        if self._lock:
            return
        amt = num(self.amt.text)
        q, r, d, g = self.vals()
        g = g if self.owner.taxed() else 0
        den = q * (1 + g / 100.0) * (1 - d / 100.0)
        if den > 0 and amt > 0:
            self._lock = True
            self.rate.text = fmt(round(amt / den, 6))
            self._lock = False
            self.recalc()

    def get(self):
        n = self.name.text.strip()
        if not n:
            return None
        q, r, d, g = self.vals()
        return dict(item_id=self.item_id, name=n, hsn=self.hsn.text.strip(), qty=q, unit=self.unit.text, rate=r,
                    disc=d, gst=g, warranty=int(pnum(self.war.text)) if self.war.text[0].isdigit() else 0,
                    serial=self.serial.text.strip())


class BillScreen(BoxLayout):
    def __init__(self, app, edit_bid=None, repeat_bid=None, **kw):
        super().__init__(orientation="vertical", **kw)
        self.app, self.rows, self.party_id = app, [], None
        self.edit_bid = edit_bid
        eb = app.db.row("SELECT * FROM bills WHERE id=?", (edit_bid,)) if edit_bid else None
        rb = app.db.row("SELECT * FROM bills WHERE id=?", (repeat_bid,)) if (repeat_bid and not edit_bid) else None
        src_bill = eb or rb
        self.firm = json.loads(eb["firm_json"]) if eb else app.firm()
        if src_bill:
            self.party_id = src_bill["party_id"]
        sv, g = scroll_list(6)
        self.add_widget(sv)
        self.g = g
        labels = [get_kind_label(k) + ("" if (app.pro or k == "Cash Memo") else " [PRO]") for k in KINDS]
        self.labels = dict(zip(labels, KINDS))
        default = src_bill["kind"] if src_bill else ("GST Invoice" if (app.pro and self.firm["gst_on"]) else "Cash Memo")
        self.kind = Sp(text=labels[KINDS.index(default)], values=labels)
        if eb:
            self.kind.disabled = True
        self.last_kind = self.kind.text
        g.add_widget(Lbl(text="[b]%s[/b]  -  %s: %s%s" % ((tr("bill_edit") + eb["no"]) if eb else tr("bill_type"),
                                                           tr("firm"), escape_markup(self.firm["name"]),
                                                           " (GST)" if self.firm["gst_on"] else ""),
                         size_hint_y=None, height=dp(24)))
        g.add_widget(self.kind)

        g.add_widget(Lbl(text=tr("inv_no_lbl"), size_hint_y=None, height=dp(20), font_size=sp(12)))
        _, _, next_no = get_next_bill_info(app.db, self.firm, default)
        self.inv_no = TI(hint_text=tr("inv_no_hint"), text=eb["no"] if eb else next_no)
        g.add_widget(self.inv_no)

        g.add_widget(Lbl(text=tr("bill_date"), size_hint_y=None, height=dp(20), font_size=sp(12)))
        self.bdate = DateField(value=eb["d"] if eb else date.today().isoformat())
        g.add_widget(self.bdate)
        g.add_widget(Lbl(text="[b]%s[/b]" % tr("customer"), size_hint_y=None, height=dp(24)))
        self.pmap = {}
        if app.pro and not eb:
            ps = app.db.q("SELECT * FROM parties ORDER BY name")
            self.pmap = {p["name"] + (" - " + p["phone"] if p["phone"] else ""): p for p in ps}
            self.psp = Sp(text=tr("walkin_cust"), values=[tr("walkin_cust")] + list(self.pmap))
            self.psp.bind(text=self.pick_party)
            g.add_widget(self.psp)
        self.cname = TI(hint_text=tr("cust_name"), text=(src_bill["cname"] or "") if src_bill else "")
        self.cphone = TI(hint_text=tr("phone"), input_filter="int", text=(src_bill["cphone"] or "") if src_bill else "")
        self.cgstin = TI(hint_text=tr("cust_gstin"), text=(src_bill["cgstin"] or "") if src_bill else "")
        self.caddr = TI(hint_text=tr("cust_addr"), text=(src_bill["caddr"] or "") if src_bill else "")
        self.cstate = Sp(text=((src_bill["cstate"] if src_bill and src_bill["cstate"] else self.firm["state"]) or "Delhi"), values=STATES)
        for w in (self.cname, self.cphone, self.cgstin, self.caddr):
            g.add_widget(w)
        g.add_widget(Lbl(text=tr("place_supply"), size_hint_y=None, height=dp(20), font_size=sp(12)))
        g.add_widget(self.cstate)
        g.add_widget(Lbl(text="[b]%s[/b]" % tr("items"), size_hint_y=None, height=dp(24)))
        self.rowbox = GridLayout(cols=1, spacing=dp(6), size_hint_y=None)
        self.rowbox.bind(minimum_height=self.rowbox.setter("height"))
        g.add_widget(self.rowbox)
        br = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6))
        a1 = Btn(text=tr("add_manual"))
        a2 = Btn(text=tr("add_inv") + ("" if app.pro else " (PRO)"), background_color=ACCENT_TEAL)
        a1.bind(on_release=lambda *a: self.add_row())
        a2.bind(on_release=lambda *a: self.pick_item())
        br.add_widget(a1)
        br.add_widget(a2)
        g.add_widget(br)
        self.extra = TI(hint_text=tr("extra_charges"), input_filter="float",
                        text=fmt(src_bill["extra"]) if src_bill and src_bill["extra"] else "")
        self.extra.bind(text=lambda *a: self.totals())
        self.mode = Sp(text=(src_bill["mode"] if src_bill else "Cash"), values=PAY_MODES)
        self.paid = TI(hint_text=tr("paid_hint"), input_filter="float")
        g.add_widget(self.extra)
        g.add_widget(self.mode)
        if eb:
            g.add_widget(Lbl(text=tr("edit_pay_note"),
                             size_hint_y=None, height=dp(44), font_size=sp(12)))
        else:
            g.add_widget(self.paid)
        self.paid.bind(text=lambda *a: self.totals())
        self.mode.bind(text=lambda *a: self.totals())
        self.tot = Lbl(text="", size_hint_y=None, height=dp(175), valign="top")
        g.add_widget(self.tot)
        sb = Btn(text=tr("update_bill") if eb else tr("save_bill"), height=dp(52), background_color=GREEN)
        sb.bind(on_release=lambda *a: self.save())
        g.add_widget(sb)
        self.kind.bind(text=self.on_kind)
        self.cstate.bind(text=lambda *a: self.refresh_rows())
        if src_bill:
            for it in app.db.q("SELECT * FROM bill_items WHERE bill_id=? ORDER BY id", (src_bill["id"],)):
                self.add_row(it)
        else:
            self.add_row()

    def kind_key(self):
        return self.labels[self.kind.text]

    def taxed(self):
        return bool(self.firm["gst_on"]) and self.kind_key() in ("GST Invoice", "Estimate")

    def inter(self):
        return bool(self.cstate.text) and self.cstate.text != self.firm["state"]

    def on_kind(self, sp_, text):
        if "[PRO]" in text and not self.app.pro:
            self.kind.text = self.last_kind
            return self.app.upsell("GST Invoice / Estimate / Challan")
        if self.kind_key() == "GST Invoice" and not self.firm["gst_on"]:
            self.kind.text = self.last_kind
            return msg("GST Invoice", "GST is not enabled for this firm. Enable it in Manage Firms." if LANG == "en"
                       else "इस फर्म में जीएसटी सक्रिय नहीं है। फर्म प्रबंधन में जाकर इसे सक्रिय करें।")
        self.last_kind = text
        if not self.edit_bid:
            _, _, next_no = get_next_bill_info(self.app.db, self.firm, self.kind_key())
            self.inv_no.text = next_no
        self.refresh_rows()

    def refresh_rows(self, *a):
        for r in self.rows:
            r.recalc()
        self.totals()

    def add_row(self, d=None):
        r = LineRow(self, d)
        self.rows.append(r)
        self.rowbox.add_widget(r)
        r.recalc()

    def remove_row(self, r):
        if len(self.rows) > 1:
            self.rows.remove(r)
            self.rowbox.remove_widget(r)
            self.totals()

    def pick_party(self, sp_, text):
        p = self.pmap.get(text)
        self.party_id = p["id"] if p else None
        if p:
            self.cname.text, self.cphone.text, self.cgstin.text = p["name"], p["phone"], p["gstin"]
            self.caddr.text = p["address"]
            if p["state"]:
                self.cstate.text = p["state"]

    def pick_item(self):
        if not self.app.pro:
            return self.app.upsell(tr("add_inv"))
        items = self.app.db.q("SELECT * FROM items ORDER BY name")
        if not items:
            return msg(tr("inventory"), tr("inv_empty"))
        b = BoxLayout(orientation="vertical", spacing=dp(6))
        s = TI(hint_text=tr("search_item"))
        b.add_widget(s)
        sv, g = scroll_list(4)
        b.add_widget(sv)
        p = popup(tr("select_item"), b, 560)

        def fill(*a):
            g.clear_widgets()
            t = s.text.lower()
            for it in [i for i in items if t in i["name"].lower()][:60]:
                bt = Btn(text="%s  |  Rs %s  |  Stock %s" % (it["name"], fmt(it["sale"]), fmt(it["stock"])),
                         background_color=(.9, .91, 1, 1), color=(.1, .1, .3, 1), font_size=sp(13))
                bt.bind(on_release=lambda x, it=it: (p.dismiss(), self.use_item(it)))
                g.add_widget(bt)

        s.bind(text=fill)
        fill()

    def use_item(self, it):
        d = dict(item_id=it["id"], name=it["name"], hsn=it["hsn"], qty=1, unit=it["unit"], rate=it["sale"],
                 gst=it["gst"], warranty=it["warranty"])
        if len(self.rows) == 1 and not self.rows[0].name.text.strip():
            self.rowbox.remove_widget(self.rows[0])
            self.rows = []
        self.add_row(d)

    def lines(self):
        return [l for l in (r.get() for r in self.rows) if l]

    def totals(self, *a):
        if not hasattr(self, "tot"):
            return
        _, t = calc_lines(self.lines(), self.taxed(), self.inter(), num(self.extra.text))
        s = "%s: Rs %.2f\n%s: Rs %.2f\n" % (tr("sub_total"), t["sub"], tr("discount"), t["disc"])
        if self.taxed():
            s += "%s: Rs %.2f\n" % (tr("taxable"), t["taxable"])
            s += ("IGST: Rs %.2f\n" % t["igst"]) if self.inter() else ("CGST: Rs %.2f   SGST: Rs %.2f\n" % (t["cgst"], t["sgst"]))
        s += "%s: Rs %.2f   %s: %.2f\n[b][size=20sp]%s: Rs %.0f[/size][/b]" % (
            tr("extra"), t["extra"], tr("round_off"), t["roundoff"], tr("total"), t["total"])
        if self.kind_key() in ("Cash Memo", "GST Invoice") and not self.edit_bid:
            txt = self.paid.text.strip()
            rec = (0.0 if self.mode.text.startswith("Credit") else t["total"]) if txt == "" else num(txt)
            d = round(rec - t["total"], 2)
            if d > 0.005:
                s += "\n" + tr("excess_paid", d)
            elif d < -0.005:
                s += "\n" + tr("due_credit", -d)
        self.tot.text = s

    def save(self):
        app = self.app
        lines = self.lines()
        if not lines or any(l["qty"] <= 0 for l in lines):
            return msg("Bill", tr("err_no_item"))
        if not app.pro and FREE_BILL_LIMIT and not self.edit_bid and bills_made(app.db) >= FREE_BILL_LIMIT:
            return app.upsell(tr("err_free_limit", FREE_BILL_LIMIT))
        kind = self.kind_key()
        cust = dict(name=self.cname.text.strip(), phone=self.cphone.text.strip(), gstin=self.cgstin.text.strip().upper(),
                    addr=self.caddr.text.strip(), state=self.cstate.text)
        if kind == "GST Invoice" and not cust["name"]:
            return msg("Bill", tr("err_gst_cust"))
        if self.edit_bid:
            try:
                update_bill(app.db, self.edit_bid, cust, lines, num(self.extra.text), self.mode.text, app.pro,
                            self.bdate.value, self.inv_no.text.strip())
            except Exception as e:
                return msg("Error", str(e))
            bid = self.edit_bid
            app.show("bills")
            return app.view_bill(bid)
        _, t = calc_lines(lines, self.taxed(), self.inter(), num(self.extra.text))
        total, txt = t["total"], self.paid.text.strip()
        credit = self.mode.text.startswith("Credit")
        received = (0.0 if credit else total) if txt == "" else num(txt)
        diff = round(received - total, 2)
        if kind in ("Cash Memo", "GST Invoice"):
            if diff < -0.005 and not cust["name"]:
                return msg(tr("due_lbl"), tr("err_due_cust", -diff), 290)
            if diff > 0.005:
                return self.ask_refund(lines, kind, cust, total, received, diff)
            if diff < -0.005 and txt != "" and not credit:
                return self.ask_short(lines, kind, cust, total, received, -diff)
        return self.finish(lines, kind, cust, "return")

    def ask_refund(self, lines, kind, cust, total, received, diff):
        app = self.app
        b = BoxLayout(orientation="vertical", spacing=dp(6))
        b.add_widget(Lbl(text=tr("excess_msg", total, received, diff), valign="top"))
        p = popup(tr("excess_title"), b, 400)

        def go(mode):
            p.dismiss()
            self.finish(lines, kind, cust, mode)

        def adv():
            if not app.pro:
                p.dismiss()
                return app.upsell(tr("keep_advance"))
            if not cust["name"]:
                return msg("Advance", tr("err_gst_cust"))
            go("advance")

        r1 = Btn(text=tr("return_change", diff), background_color=GREEN)
        r2 = Btn(text=tr("keep_advance") + ("" if app.pro else " (PRO)"), background_color=ACCENT_TEAL)
        r3 = Btn(text=tr("cancel_edit_paid"), background_color=GREY)
        r1.bind(on_release=lambda *a: go("return"))
        r2.bind(on_release=lambda *a: adv())
        r3.bind(on_release=p.dismiss)
        for x in (r1, r2, r3):
            b.add_widget(x)

    def ask_short(self, lines, kind, cust, total, received, short):
        b = BoxLayout(orientation="vertical", spacing=dp(6))
        b.add_widget(Lbl(text=tr("short_msg", total, received, short, escape_markup(cust["name"])), valign="top"))
        p = popup(tr("short_title"), b, 380)
        y = Btn(text=tr("save_credit"), background_color=GREEN)
        n = Btn(text=tr("go_back"), background_color=GREY)
        y.bind(on_release=lambda *a: (p.dismiss(), self.finish(lines, kind, cust, "return")))
        n.bind(on_release=p.dismiss)
        b.add_widget(y)
        b.add_widget(n)

    def finish(self, lines, kind, cust, refund_mode):
        app = self.app
        try:
            bid, no = create_bill(app.db, self.firm, kind, cust, lines, num(self.extra.text), self.mode.text,
                                  self.paid.text, self.party_id, app.pro, refund_mode, self.bdate.value,
                                  self.inv_no.text.strip())
        except Exception as e:
            return msg("Error", str(e))
        b = BoxLayout(orientation="vertical", spacing=dp(6))
        b.add_widget(Lbl(text=tr("bill_saved", no), size_hint_y=None, height=dp(30)))
        p = popup("Done", b, 330)
        for txt, fn, col in ((tr("view_a4"), lambda: app.view_bill(bid), None),
                             (tr("view_80mm") + ("" if app.pro else " (PRO)"), lambda: app.view_bill(bid, True), ACCENT_TEAL),
                             (tr("share_wa"), lambda: app.share_bill_text(bid), GREEN),
                             (tr("new_bill"), lambda: app.show("bill"), GREY)):
            bt = Btn(text=txt)
            if col:
                bt.background_color = col
            bt.bind(on_release=lambda x, fn=fn, t=txt: ((p.dismiss() if t == tr("new_bill") else None), fn()))
            b.add_widget(bt)


# ---------------------------------------------------------------- Bills list
class BillsScreen(BoxLayout):
    PAGE = 25

    def __init__(self, app, **kw):
        super().__init__(orientation="vertical", **kw)
        self.app, self.limit = app, self.PAGE
        self.s = TI(hint_text=tr("search_bills"), size_hint_y=None)
        self.add_widget(self.s)
        top = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(6), padding=(dp(8), 0))
        self.flt_opts = [tr("all_bills"), tr("due_bills"), tr("paid_bills")]
        self.flt = Sp(text=self.flt_opts[0], values=self.flt_opts, size_hint_x=.45)
        self.tot = Lbl(text="", font_size=sp(13))
        top.add_widget(self.flt)
        top.add_widget(self.tot)
        self.add_widget(top)
        dr = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(4), padding=(dp(8), 0))
        self.d1 = DateField(empty_text=tr("from_date"), allow_clear=True, on_change=lambda v: self.reset())
        self.d2 = DateField(empty_text=tr("to_date"), allow_clear=True, on_change=lambda v: self.reset())
        dr.add_widget(self.d1)
        dr.add_widget(self.d2)
        self.add_widget(dr)
        sv, self.g = scroll_list(8)
        self.add_widget(sv)
        self.s.bind(text=lambda *a: self.reset())
        self.flt.bind(text=lambda *a: self.reset())
        self.fill()

    def reset(self):
        self.limit = self.PAGE
        self.fill()

    def more(self):
        self.limit += self.PAGE
        self.fill()

    def fill(self):
        app, g = self.app, self.g
        g.clear_widgets()
        t = "%" + self.s.text.strip() + "%"
        where = "firm_id=? AND (no LIKE ? OR cname LIKE ? OR cphone LIKE ?)"
        if self.flt.text == self.flt_opts[1]:
            where += " AND due>0.005"
        elif self.flt.text == self.flt_opts[2]:
            where += " AND due<=0.005 AND kind IN %s" % SALE_KINDS
        self.tot.text = "%s: [b][color=#c0392b]Rs %.0f[/color][/b]" % (tr("total_due_lbl"), app.db.val(
            "SELECT COALESCE(SUM(due),0) FROM bills WHERE firm_id=?", (app.firm_id,)))
        prm = [app.firm_id, t, t, t]
        if self.d1.value:
            where += " AND d>=?"
            prm.append(self.d1.value)
        if self.d2.value:
            where += " AND d<=?"
            prm.append(self.d2.value)
        rows = app.db.q("SELECT * FROM bills WHERE " + where + " ORDER BY d DESC, id DESC LIMIT ?",
                        tuple(prm + [self.limit]))
        E = escape_markup
        for b in rows:
            c = card(132)
            c.add_widget(Lbl(text="[b]%s[/b]   %s   [color=#6b6b80]%s[/color]" % (b["no"], b["d"], get_kind_label(b["kind"])),
                             size_hint_y=None, height=dp(22), font_size=sp(13)))
            c.add_widget(Lbl(text="%s    [b]Rs %.0f[/b]" % (E(b["cname"] or tr("cash_cust")), b["total"]),
                             size_hint_y=None, height=dp(24)))
            if b["kind"] in SALE:
                st = ("[color=#1e8e4e]%s Rs %.0f[/color]    [color=#c0392b][b]%s Rs %.0f[/b][/color]" % (
                    tr("received_lbl"), b["paid"], tr("due_lbl"), b["due"])) \
                    if b["due"] > 0.005 else ("[color=#1e8e4e][b]%s[/b][/color]" % tr("fully_paid"))
            else:
                st = ""
            c.add_widget(Lbl(text=st, size_hint_y=None, height=dp(24), font_size=sp(13)))
            r = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(4))
            for txt, fn, col in ((tr("view_btn"), lambda b=b: app.view_bill(b["id"]), None),
                                 (tr("pay_btn"), lambda b=b: app.payments_popup(b["id"], self.fill), GREEN),
                                 (tr("edit_btn"), lambda b=b: app.edit_bill(b["id"]), AMBER),
                                 (tr("repeat_btn"), lambda b=b: app.repeat_bill(b["id"]), ACCENT_TEAL),
                                 (tr("del_btn"), lambda b=b: confirm(tr("del_btn"), tr("del_bill_q", b["no"]),
                                                                     lambda: (delete_bill(app.db, b["id"]), self.fill())), RED)):
                bt = Btn(text=txt, height=dp(40), font_size=sp(12))
                if col:
                    bt.background_color = col
                bt.bind(on_release=lambda x, fn=fn: fn())
                r.add_widget(bt)
            c.add_widget(r)
            g.add_widget(c)
        if not rows:
            g.add_widget(Lbl(text=tr("no_bills"), size_hint_y=None, height=dp(40)))
        elif len(rows) >= self.limit:
            mb = Btn(text=tr("load_more", self.PAGE), background_color=GREY)
            mb.bind(on_release=lambda *a: self.more())
            g.add_widget(mb)


# ---------------------------------------------------------------- Inventory
class InvScreen(BoxLayout):
    FIELDS = [("name", "Item Name", "text"), ("hsn", "HSN / SAC", "text"), ("unit", "Unit", "spin", UNITS),
              ("buy", "Purchase Price", "num"), ("sale", "Sale Price (Before GST)", "num"),
              ("gst", "GST %", "spin", GST_OPTS), ("warranty", "Default Warranty", "spin", WAR_OPTS),
              ("stock", "Stock Qty", "num"), ("low", "Low Stock Alert (Qty)", "num")]

    def __init__(self, app, **kw):
        super().__init__(orientation="vertical", **kw)
        self.app = app
        top = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6), padding=(dp(8), 0))
        self.s = TI(hint_text=tr("search_item"))
        ad = Btn(text=tr("add_btn"), size_hint_x=.3)
        ad.bind(on_release=lambda *a: self.edit({}))
        top.add_widget(self.s)
        top.add_widget(ad)
        self.add_widget(top)
        sv, self.g = scroll_list(8)
        self.add_widget(sv)
        self.s.bind(text=lambda *a: self.fill())
        self.fill()

    def fill(self):
        g = self.g
        g.clear_widgets()
        for it in self.app.db.q("SELECT * FROM items WHERE name LIKE ? ORDER BY name LIMIT 60", ("%" + self.s.text + "%",)):
            lowflag = it["low"] > 0 and it["stock"] <= it["low"]
            c = card(100)
            c.add_widget(Lbl(text="[b]%s[/b]   HSN %s%s" % (it["name"], it["hsn"] or "-",
                                                          "   [color=#c0392b][b]LOW STOCK[/b][/color]" if lowflag else ""),
                             size_hint_y=None, height=dp(24)))
            c.add_widget(Lbl(text="Sale Rs %s | Buy Rs %s | GST %s%% | Warranty %s | Stock [b]%s[/b] %s" % (
                fmt(it["sale"]), fmt(it["buy"]), fmt(it["gst"]), war_text(it["warranty"]), fmt(it["stock"]), it["unit"]),
                size_hint_y=None, height=dp(34), font_size=sp(12)))
            r = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(6))
            e, d = Btn(text=tr("edit_btn"), height=dp(34)), Btn(text=tr("del_btn"), height=dp(34), background_color=RED)
            e.bind(on_release=lambda x, it=it: self.edit(it))
            d.bind(on_release=lambda x, it=it: confirm(tr("del_btn"), "%s?" % it["name"], lambda: (
                self.app.db.x("DELETE FROM items WHERE id=?", (it["id"],)), self.fill())))
            r.add_widget(e)
            r.add_widget(d)
            c.add_widget(r)
            g.add_widget(c)

    def edit(self, it):
        init = dict(it)
        if it:
            init["gst"], init["warranty"] = gst_text(it["gst"]), war_text(it["warranty"])

        def ok(d):
            if not d["name"]:
                msg(tr("inventory"), tr("name_req"))
                return False
            vals = (d["name"], d["hsn"], d["unit"], num(d["buy"]), num(d["sale"]), pnum(d["gst"]),
                    int(pnum(d["warranty"])) if d["warranty"][0].isdigit() else 0, num(d["stock"]), num(d["low"]))
            if it:
                self.app.db.x("UPDATE items SET name=?,hsn=?,unit=?,buy=?,sale=?,gst=?,warranty=?,stock=?,low=? WHERE id=?",
                              vals + (it["id"],))
            else:
                self.app.db.x("INSERT INTO items(name,hsn,unit,buy,sale,gst,warranty,stock,low) VALUES(?,?,?,?,?,?,?,?,?)", vals)
            self.fill()

        form("Item", self.FIELDS, ok, init)


# ---------------------------------------------------------------- Warranty
class WarScreen(BoxLayout):
    def __init__(self, app, **kw):
        super().__init__(orientation="vertical", **kw)
        self.app = app
        self.s = TI(hint_text=tr("search_war"), size_hint_y=None)
        self.add_widget(self.s)
        sv, self.g = scroll_list(8)
        self.add_widget(sv)
        self.s.bind(text=lambda *a: self.fill())
        self.fill()

    def fill(self):
        g, t = self.g, "%" + self.s.text.strip() + "%"
        g.clear_widgets()
        today = date.today()
        rows = self.app.db.q("SELECT bi.*, b.d, b.no, b.cname, b.cphone FROM bill_items bi JOIN bills b ON b.id=bi.bill_id "
                             "WHERE b.firm_id=? AND bi.warranty>0 AND b.kind IN ('GST Invoice','Cash Memo') AND "
                             "(bi.serial LIKE ? OR bi.name LIKE ? OR b.cname LIKE ? OR b.cphone LIKE ?) ORDER BY b.id DESC LIMIT 60",
                             (self.app.firm_id, t, t, t, t))
        for r in rows:
            buy = date.fromisoformat(r["d"])
            till = add_months(buy, int(r["warranty"]))
            left = (till - today).days
            if left < 0:
                badge = "[color=#c0392b][b]EXPIRED[/b][/color]"
            elif left <= 30:
                badge = "[color=#d35400][b]EXPIRING SOON (%dd)[/b][/color]" % left
            else:
                badge = "[color=#1e8e4e][b]ACTIVE (%dd)[/b][/color]" % left
            c = card(112)
            c.add_widget(Lbl(text="[b]%s[/b]   %s" % (r["name"], badge), size_hint_y=None, height=dp(24)))
            c.add_widget(Lbl(text="S/N: %s\nCustomer: %s %s   Bill: %s\nPurchased: %s   Valid till: [b]%s[/b]  (%d Months)" % (
                r["serial"] or "-", r["cname"] or "-", r["cphone"] or "", r["no"], buy.strftime("%d-%m-%Y"),
                till.strftime("%d-%m-%Y"), r["warranty"]), font_size=sp(12)))
            g.add_widget(c)
        if not rows:
            g.add_widget(Lbl(text=tr("no_war"), size_hint_y=None, height=dp(50)))


# ---------------------------------------------------------------- Khata
class KhataScreen(BoxLayout):
    FIELDS = [("name", "Party Name", "text"), ("phone", "Phone", "text"), ("gstin", "GSTIN", "text"),
              ("address", "Address", "text"), ("state", "State", "spin", STATES),
              ("kind", "Type", "spin", ["Customer", "Supplier"])]

    def __init__(self, app, **kw):
        super().__init__(orientation="vertical", **kw)
        self.app = app
        self.head = Lbl(text="", size_hint_y=None, height=dp(40), padding=(dp(8), 0))
        top = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(6), padding=(dp(8), 0))
        ad = Btn(text=tr("new_party"))
        ad.bind(on_release=lambda *a: self.edit({}))
        top.add_widget(ad)
        self.add_widget(self.head)
        self.add_widget(top)
        sv, self.g = scroll_list(8)
        self.add_widget(sv)
        self.fill()

    def fill(self):
        g = self.g
        g.clear_widgets()
        ps = party_balances(self.app.db)
        rec = sum(p["bal"] for p in ps if p["bal"] > 0)
        pay = -sum(p["bal"] for p in ps if p["bal"] < 0)
        self.head.text = "%s: [b][color=#c0392b]Rs %.0f[/color][/b]     %s: [b][color=#1e8e4e]Rs %.0f[/color][/b]" % (
            tr("to_receive"), rec, tr("to_pay"), pay)
        for p in ps:
            c = card(120)
            bal = p["bal"]
            btxt = ("[color=#c0392b]%s Rs %.0f[/color]" % (tr("to_receive"), bal)) if bal > 0 else (
                ("[color=#1e8e4e]%s Rs %.0f[/color]" % (tr("to_pay"), -bal)) if bal < 0 else tr("settled"))
            c.add_widget(Lbl(text="[b]%s[/b] (%s)  %s" % (p["name"], p["kind"], p["phone"]), size_hint_y=None, height=dp(24)))
            c.add_widget(Lbl(text=btxt, size_hint_y=None, height=dp(24)))
            r = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(3))
            for txt, fn, col in ((tr("jama_btn"), lambda p=p: self.entry(p, "Jama"), GREEN),
                                 (tr("udhaar_btn"), lambda p=p: self.entry(p, "Udhaar"), AMBER),
                                 (tr("hist_btn"), lambda p=p: self.history(p), ACCENT_TEAL),
                                 (tr("edit_btn"), lambda p=p: self.edit(p), None),
                                 ("Del", lambda p=p: confirm(tr("del_btn"), "%s?" % p["name"], lambda: self.delete(p)), RED)):
                bt = Btn(text=txt, height=dp(38), font_size=sp(11))
                if col:
                    bt.background_color = col
                bt.bind(on_release=lambda x, fn=fn: fn())
                r.add_widget(bt)
            c.add_widget(r)
            g.add_widget(c)

    def entry(self, p, kind):
        def ok(d):
            a = num(d["amount"])
            if a <= 0:
                return False
            self.app.db.x("INSERT INTO ledger(party_id,d,kind,amount,note) VALUES(?,?,?,?,?)",
                          (p["id"], d["d"] or date.today().isoformat(), kind, a, d["note"]))
            self.fill()

        form("%s - %s" % (tr("jama_btn") if kind == "Jama" else tr("udhaar_btn"), p["name"]),
             [("amount", tr("amount_lbl"), "num"), ("d", tr("bill_date"), "date"), ("note", tr("note_lbl"), "text")], ok,
             {"d": date.today().isoformat()})

    def history(self, p):
        sv, g = scroll_list(2)
        for l in self.app.db.q("SELECT * FROM ledger WHERE party_id=? ORDER BY id DESC LIMIT 100", (p["id"],)):
            col = "#1e8e4e" if l["kind"] == "Jama" else "#c0392b"
            g.add_widget(Lbl(text="%s  [color=%s][b]%s Rs %.0f[/b][/color]  %s" % (l["d"], col, l["kind"], l["amount"], l["note"]),
                             size_hint_y=None, height=dp(30), font_size=sp(13)))
        b = BoxLayout(orientation="vertical")
        b.add_widget(sv)
        ok = Btn(text=tr("close"))
        b.add_widget(ok)
        pp = popup(tr("hist_btn") + " - " + p["name"], b, 520)
        ok.bind(on_release=pp.dismiss)

    def delete(self, p):
        self.app.db.x("UPDATE bills SET party_id=NULL WHERE party_id=?", (p["id"],))
        self.app.db.x("DELETE FROM ledger WHERE party_id=?", (p["id"],))
        self.app.db.x("DELETE FROM parties WHERE id=?", (p["id"],))
        self.fill()

    def edit(self, p):
        init = dict(p) if p else {"state": "Delhi"}

        def ok(d):
            if not d["name"]:
                msg("Party", tr("name_req"))
                return False
            v = (d["name"], d["phone"], d["gstin"].upper(), d["address"], d["state"], d["kind"])
            if p:
                self.app.db.x("UPDATE parties SET name=?,phone=?,gstin=?,address=?,state=?,kind=? WHERE id=?", v + (p["id"],))
            else:
                self.app.db.x("INSERT INTO parties(name,phone,gstin,address,state,kind) VALUES(?,?,?,?,?,?)", v)
            self.fill()

        form("Party", self.FIELDS, ok, init)


# ---------------------------------------------------------------- Expenses
class ExpScreen(BoxLayout):
    def __init__(self, app, **kw):
        super().__init__(orientation="vertical", **kw)
        self.app = app
        self.head = Lbl(text="", size_hint_y=None, height=dp(36), padding=(dp(8), 0))
        ad = Btn(text=tr("add_exp"))
        ad.bind(on_release=lambda *a: self.add())
        self.add_widget(self.head)
        self.add_widget(ad)
        sv, self.g = scroll_list(6)
        self.add_widget(sv)
        self.fill()

    def fill(self):
        db, g = self.app.db, self.g
        g.clear_widgets()
        m1 = date.today().replace(day=1).isoformat()
        self.head.text = "%s: [b]Rs %.0f[/b]" % (tr("month_exp_lbl"), db.val("SELECT COALESCE(SUM(amount),0) FROM expenses WHERE d>=?", (m1,)))
        for e in db.q("SELECT * FROM expenses ORDER BY d DESC, id DESC LIMIT 60"):
            c = card(64, orientation="horizontal")
            c.add_widget(Lbl(text="[b]%s[/b]\n%s  %s" % (e["title"], e["d"], e["note"]), font_size=sp(13)))
            c.add_widget(Lbl(text="[b]Rs %.0f[/b]" % e["amount"], size_hint_x=.35, halign="right"))
            d = Btn(text="X", size_hint=(None, None), size=(dp(40), dp(40)), background_color=RED)
            d.bind(on_release=lambda x, e=e: confirm(tr("del_btn"), "%s?" % e["title"], lambda: (db.x("DELETE FROM expenses WHERE id=?", (e["id"],)), self.fill())))
            c.add_widget(d)
            g.add_widget(c)

    def add(self):
        def ok(d):
            if not d["title"] or num(d["amount"]) <= 0:
                return False
            self.app.db.x("INSERT INTO expenses(d,title,amount,note) VALUES(?,?,?,?)",
                          (d["d"] or date.today().isoformat(), d["title"], num(d["amount"]), d["note"]))
            self.fill()

        form(tr("new_exp"), [("title", tr("exp_title_lbl"), "text"), ("amount", tr("amount_lbl"), "num"),
                             ("d", tr("bill_date"), "date"), ("note", tr("note_lbl"), "text")], ok,
             {"d": date.today().isoformat()})


# ---------------------------------------------------------------- Reports
class RepScreen(BoxLayout):
    def __init__(self, app, **kw):
        super().__init__(orientation="vertical", **kw)
        self.app = app
        self.per = Sp(text="This Month", values=["This Month", "Last Month", "This Year", "All Time", "Custom Date"])
        a0, b0 = period_range("This Month")
        self.f1 = DateField(value=a0, on_change=lambda v: self.custom())
        self.f2 = DateField(value=b0, on_change=lambda v: self.custom())
        self.add_widget(self.per)
        dr = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(4), padding=(dp(8), 0))
        dr.add_widget(self.f1)
        dr.add_widget(self.f2)
        self.add_widget(dr)
        self.per.bind(text=lambda *a: self.on_per())
        sv, self.g = scroll_list(6)
        self.add_widget(sv)
        self.fill()

    def fill(self):
        app, g = self.app, self.g
        g.clear_widgets()
        d1, d2 = self.f1.value or "2000-01-01", self.f2.value or "2999-12-31"
        if d1 > d2:
            d1, d2 = d2, d1
        rep = gst_report(app.db, app.firm_id, d1, d2)

        def head(t):
            g.add_widget(Lbl(text="[b]%s[/b]" % t, size_hint_y=None, height=dp(28), color=PRIMARY))

        head("GSTR-1 Summary  (%s to %s)" % (d1, d2))
        b2b_tax = sum(r["taxable"] for r in rep["b2b"])
        b2b_gst = sum(r["cgst"] + r["sgst"] + r["igst"] for r in rep["b2b"])
        c = card(110)
        c.add_widget(Lbl(text="B2B invoices: [b]%d[/b]   Taxable Rs %.2f   Tax Rs %.2f\n"
                              "B2C invoices: [b]%d[/b]   Taxable Rs %.2f   Tax Rs %.2f" % (
                                  len(rep["b2b"]), b2b_tax, b2b_gst, rep["b2c"]["n"], rep["b2c"]["taxable"], rep["b2c"]["tax"]),
                         font_size=sp(13)))
        g.add_widget(c)
        head("Rate-wise Tax")
        for r in rep["rates"]:
            ig = r["igst"] or 0
            intra = (r["tax"] or 0) - ig
            g.add_widget(Lbl(text="GST %s%%:  Taxable %.2f | CGST %.2f | SGST %.2f | IGST %.2f" % (
                fmt(r["gst"]), r["taxable"], intra / 2, intra / 2, ig), size_hint_y=None, height=dp(34), font_size=sp(12)))
        head("HSN-wise Sales")
        for r in rep["hsn"]:
            g.add_widget(Lbl(text="HSN [b]%s[/b] @%s%%  Qty %s  Taxable %.2f  Tax %.2f" % (
                r["hsn"] or "-", fmt(r["gst"]), fmt(r["qty"]), r["taxable"], r["tax"]), size_hint_y=None, height=dp(34), font_size=sp(12)))
        if not rep["hsn"]:
            g.add_widget(Lbl(text="No GST invoices in this period.", size_hint_y=None, height=dp(30)))
        head("Export / Backup")
        e = Btn(text=tr("export_csv"))
        e.bind(on_release=lambda *a: self.export(d1, d2))
        k = Btn(text=tr("db_backup"), background_color=ACCENT_TEAL)
        k.bind(on_release=lambda *a: self.backup())
        g.add_widget(e)
        g.add_widget(k)

    def on_per(self):
        if self.per.text != "Custom Date":
            if self.per.text == "All Time":
                a, b = "2000-01-01", date(date.today().year + 1, 12, 31).isoformat()
            else:
                a, b = period_range(self.per.text)
            self.f1.set(a)
            self.f2.set(b)
        self.fill()

    def custom(self):
        if self.per.text != "Custom Date":
            self.per.text = "Custom Date"
        else:
            self.fill()

    def export(self, d1, d2):
        try:
            f = export_all(self.app.db, self.app.firm_id, d1, d2, out_dir())
            msg("Export Complete", "%d CSV files saved at:\n%s" % (len(f), os.path.dirname(f[0])), 280)
        except Exception as e:
            msg("Error", str(e))

    def backup(self):
        try:
            self.app.db.c.commit()
            p = os.path.join(out_dir(), "vyaparbill_backup_%s.db" % datetime.now().strftime("%Y%m%d_%H%M"))
            dst = sqlite3.connect(p)
            self.app.db.c.backup(dst)
            dst.close()
            msg("Backup Complete", p, 260)
        except Exception as e:
            msg("Error", str(e))


# ---------------------------------------------------------------- Firms
class FirmScreen(BoxLayout):
    def __init__(self, app, **kw):
        super().__init__(orientation="vertical", **kw)
        self.app = app
        ad = Btn(text=tr("new_firm"))
        ad.bind(on_release=lambda *a: app.edit_firm({}, cb=self.fill))
        self.add_widget(ad)
        sv, self.g = scroll_list(8)
        self.add_widget(sv)
        self.fill()

    def fill(self):
        app, g = self.app, self.g
        g.clear_widgets()
        for f in app.db.q("SELECT * FROM firms ORDER BY id"):
            cur = f["id"] == app.firm_id
            c = card(120)
            c.add_widget(Lbl(text="[b]%s[/b]  %s" % (f["name"], ("[color=#1e8e4e]%s[/color]" % tr("active_lbl")) if cur else ""),
                             size_hint_y=None, height=dp(24)))
            c.add_widget(Lbl(text="%s | %s | %s" % ("GST: " + f["gstin"] if f["gst_on"] else "Non-GST", f["state"], f["phone"]),
                             size_hint_y=None, height=dp(22), font_size=sp(12)))
            r = BoxLayout(size_hint_y=None, height=dp(40), spacing=dp(6))
            u, e, d = Btn(text=tr("use_btn"), background_color=GREEN), Btn(text=tr("edit_btn")), Btn(text=tr("del_btn"), background_color=RED)
            u.bind(on_release=lambda x, f=f: (app.set_firm(f["id"]), self.fill()))
            e.bind(on_release=lambda x, f=f: app.edit_firm(f, cb=self.fill))
            d.bind(on_release=lambda x, f=f: self.delete(f))
            for w in (u, e, d):
                r.add_widget(w)
            c.add_widget(r)
            g.add_widget(c)

    def delete(self, f):
        db = self.app.db
        if db.val("SELECT COUNT(*) FROM firms") < 2:
            return msg("Firm", "At least one firm must remain.")
        if db.val("SELECT COUNT(*) FROM bills WHERE firm_id=?", (f["id"],)):
            return msg("Firm", "Cannot delete a firm that has existing bills.")

        def go():
            db.x("DELETE FROM firms WHERE id=?", (f["id"],))
            if self.app.firm_id == f["id"]:
                self.app.set_firm(db.val("SELECT MIN(id) FROM firms"))
            self.fill()

        confirm(tr("del_btn"), "%s?" % f["name"], go)


# ---------------------------------------------------------------- License screen
class LicScreen(BoxLayout):
    def __init__(self, app, **kw):
        super().__init__(orientation="vertical", **kw)
        self.app = app
        sv, g = scroll_list(8)
        self.add_widget(sv)
        paid_ok, p_exp, p_left = has_paid_license(app.db)
        trial_ok, t_exp, t_left = trial_status(app.db)

        if paid_ok:
            st = "[b][color=#1e8e4e]PRO ACTIVE[/color][/b]\nKey: %s\nValid till: [b]%s[/b]  (%d days remaining)" % (
                app.db.get("key"), fdate(p_exp.isoformat()), p_left)
        elif trial_ok:
            st = "[b][color=#0f766e]7-DAY FREE TRIAL ACTIVE[/color][/b]\nTrial ends: [b]%s[/b]  (%d days remaining)" % (
                fdate(t_exp.isoformat()), t_left)
        elif p_exp:
            st = "[b][color=#c0392b]PRO EXPIRED[/color][/b]  (%s)\nEnter a new key to renew." % fdate(p_exp.isoformat())
        else:
            st = "[b][color=#c0392b]FREE VERSION[/color][/b]"

        g.add_widget(Lbl(text=st, size_hint_y=None, height=dp(84), font_size=sp(15)))

        if not paid_ok or p_left <= RENEW_WINDOW_DAYS:
            self.key = TI(hint_text="VPRO-XXXX-XXXX-XXXX", write_tab=False)
            g.add_widget(self.key)
            a = Btn(text="ACTIVATE" if not paid_ok else "RENEW (+%d Months)" % LICENSE_MONTHS, background_color=GREEN, height=dp(50))
            a.bind(on_release=lambda *x: self.activate())
            g.add_widget(a)
            g.add_widget(Lbl(text="Offer: [s][color=#c0392b]%s[/color][/s] -> [b][color=#0f766e]%s[/color][/b] — Hurry!" % (
                PRO_ORIGINAL_PRICE_TEXT, PRO_PRICE_TEXT), size_hint_y=None, height=dp(36)))
            b = Btn(text=tr("buy_key"), background_color=GREEN)
            b.bind(on_release=lambda *x: app.buy())
            g.add_widget(b)

        feats = ("[b]Pro Features:[/b]\n- Unlimited bills (%d months)\n- GST Tax Invoice (CGST/SGST/IGST), Estimate, Challan\n"
                 "- Inventory & HSN master, automatic stock deduction, low-stock alerts\n- Warranty & Serial/IMEI tracker\n"
                 "- Parties / Customer & Supplier Ledger\n- Expense tracking\n- GSTR-1 + HSN reports\n- 80mm thermal receipt PDF\n"
                 "- Multi-firm support\n- CSV export & Database Backup") % LICENSE_MONTHS
        g.add_widget(Lbl(text=feats, size_hint_y=None, height=dp(260), valign="top"))

    def activate(self):
        err = activate_license(self.app.db, self.key.text)
        if err:
            return msg("Key Error", err, 330)
        self.app.pro = license_status(self.app.db)[0]
        self.app.refresh_badge()
        msg("Congratulations!", "Pro unlocked for %d months!" % LICENSE_MONTHS, 300)
        self.app.show("dash")


# ---------------------------------------------------------------- App
MENU_KEYS = [
    ("dash", "dashboard", False),
    ("bill", "create_bill", False),
    ("bills", "bills_list", False),
    ("inv", "inventory", True),
    ("war", "warranty", True),
    ("khata", "khata", True),
    ("exp", "expenses", True),
    ("rep", "reports", True),
    ("firms", "firms", True),
    ("lic", "license", False),
]
SCREENS = {"dash": DashScreen, "bill": BillScreen, "bills": BillsScreen, "inv": InvScreen, "war": WarScreen,
           "khata": KhataScreen, "exp": ExpScreen, "rep": RepScreen, "firms": FirmScreen, "lic": LicScreen}


class VyaparApp(App):
    title = APP_NAME

    def build(self):
        global LANG
        Window.clearcolor = BG_SOFT
        Window.softinput_mode = "below_target"
        os.makedirs(self.user_data_dir, exist_ok=True)
        self.db = DB(os.path.join(self.user_data_dir, "vyaparbill.db"))

        f_local = find_unicode_font(self.user_data_dir)
        if f_local:
            register_hindi_font(f_local)
        else:
            ensure_hindi_font(self.user_data_dir, on_ready=self._on_font_downloaded)

        LANG = self.db.get("lang", "en") or "en"
        # Initialize trial start date on first launch
        trial_status(self.db)
        self.pro = license_status(self.db)[0]
        fid = int(self.db.get("firm", 0) or 0)
        self.firm_id = fid if self.db.val("SELECT 1 FROM firms WHERE id=?", (fid,)) else self.db.val("SELECT MIN(id) FROM firms")
        self.cur = "dash"

        root = BoxLayout(orientation="vertical")
        bar = Panel(bg=PRIMARY, rad=0, size_hint_y=None, height=dp(56), padding=dp(8), spacing=dp(6))
        self.mb = Btn(text=tr("menu"), size_hint_x=None, width=dp(68), background_color=(1, 1, 1, .22))
        self.mb.bind(on_release=lambda *a: self.drawer())
        self.ttl = Lbl(text=APP_NAME, color=(1, 1, 1, 1), font_size=sp(16))
        self.lang_btn = Btn(text="हिन्दी" if LANG == "en" else "EN", size_hint_x=None, width=dp(64),
                            height=dp(36), pos_hint={"center_y": .5}, background_color=ACCENT_TEAL)
        self.lang_btn.bind(on_release=lambda *a: self.toggle_lang())
        self.badge = Btn(text="", size_hint_x=None, width=dp(66), height=dp(36), pos_hint={"center_y": .5})
        self.badge.bind(on_release=lambda *a: self.show("lic"))
        for w in (self.mb, self.ttl, self.lang_btn, self.badge):
            bar.add_widget(w)
        self.body = BoxLayout()
        root.add_widget(bar)
        root.add_widget(self.body)
        self.refresh_badge()
        Window.bind(on_keyboard=self.on_key)
        if platform == "android":
            try:
                from android.permissions import request_permissions, Permission
                perms = [Permission.WRITE_EXTERNAL_STORAGE, Permission.READ_EXTERNAL_STORAGE]
                if hasattr(Permission, "MANAGE_EXTERNAL_STORAGE"):
                    perms.append(Permission.MANAGE_EXTERNAL_STORAGE)
                request_permissions(perms)
            except Exception:
                pass
        Clock.schedule_once(lambda dt: self.show("dash"), 0)
        Clock.schedule_once(lambda dt: self.maybe_show_daily_offer(), 0.4)
        return root

    def maybe_show_daily_offer(self):
        """Shows Pro offer popup once per day on first open when paid license is not active."""
        paid_ok, _, _ = has_paid_license(self.db)
        if paid_ok:
            return
        today_str = date.today().isoformat()
        if self.db.get("last_offer_popup") == today_str:
            return
        self.db.set("last_offer_popup", today_str)

        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=dp(6))
        box.add_widget(Lbl(text=tr("daily_offer_msg", PRO_ORIGINAL_PRICE_TEXT, PRO_PRICE_TEXT),
                           valign="top", font_size=sp(14)))
        buy_b = Btn(text=tr("buy_key"), background_color=GREEN, height=dp(46))
        key_b = Btn(text=tr("enter_key"), background_color=PRIMARY, height=dp(44))
        lat_b = Btn(text=tr("later"), background_color=GREY, height=dp(42))
        box.add_widget(buy_b)
        box.add_widget(key_b)
        box.add_widget(lat_b)
        p = popup(tr("daily_offer_title"), box, 390)
        buy_b.bind(on_release=lambda *a: (p.dismiss(), self.buy()))
        key_b.bind(on_release=lambda *a: (p.dismiss(), self.show("lic")))
        lat_b.bind(on_release=p.dismiss)

    def _on_font_downloaded(self, font_path):
        def apply_ui(dt):
            if register_hindi_font(font_path):
                self.mb.font_name = ACTIVE_FONT_NAME
                self.ttl.font_name = ACTIVE_FONT_NAME
                self.lang_btn.font_name = ACTIVE_FONT_NAME
                self.badge.font_name = ACTIVE_FONT_NAME
                self.show(self.cur)
        Clock.schedule_once(apply_ui, 0)

    def toggle_lang(self):
        global LANG
        new_lang = "hi" if LANG == "en" else "en"
        if new_lang == "hi" and not UI_FONT:
            f_check = find_unicode_font(self.user_data_dir)
            if f_check:
                register_hindi_font(f_check)
            else:
                ensure_hindi_font(self.user_data_dir, on_ready=self._on_font_downloaded)
                msg(STRINGS["en"]["font_missing_title"], STRINGS["en"]["font_missing_msg"], 290)
        LANG = new_lang
        self.db.set("lang", LANG)
        self.mb.text = tr("menu")
        self.lang_btn.text = "हिन्दी" if LANG == "en" else "EN"
        self.show(self.cur)

    def firm(self):
        return self.db.row("SELECT * FROM firms WHERE id=?", (self.firm_id,))

    def set_firm(self, fid):
        self.firm_id = fid
        self.db.set("firm", fid)

    def refresh_badge(self):
        paid_ok, _, _ = has_paid_license(self.db)
        trial_ok, _, trial_left = trial_status(self.db)
        if paid_ok:
            self.badge.text = "PRO"
            self.badge.background_color = GREEN
        elif trial_ok:
            self.badge.text = "TRIAL %dd" % trial_left
            self.badge.background_color = ACCENT_TEAL
        else:
            self.badge.text = "FREE"
            self.badge.background_color = AMBER

    def show(self, name):
        self.pro = license_status(self.db)[0]
        self.refresh_badge()
        menu_map = {m[0]: (tr(m[1]), m[2]) for m in MENU_KEYS}
        if name in menu_map and menu_map[name][1] and not self.pro:
            return self.upsell(menu_map[name][0])
        self.cur = name
        self.ttl.text = menu_map.get(name, (APP_NAME, False))[0]
        self.body.clear_widgets()
        self.body.add_widget(SCREENS[name](self))
        gc.collect()

    def edit_bill(self, bid):
        self.cur = "bill"
        self.ttl.text = tr("bill_edit")
        self.body.clear_widgets()
        self.body.add_widget(BillScreen(self, edit_bid=bid))
        gc.collect()

    def repeat_bill(self, bid):
        self.cur = "bill"
        self.ttl.text = tr("create_bill")
        self.body.clear_widgets()
        self.body.add_widget(BillScreen(self, repeat_bid=bid))
        gc.collect()

    def drawer(self):
        mv = ModalView(size_hint=(.8, 1), anchor_x="left", background="", background_color=(1, 1, 1, 1),
                       overlay_color=(0, 0, 0, .55))
        b = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(6))
        b.add_widget(Lbl(text="[b]%s[/b]\n%s" % (tr("navigation"), escape_markup(self.firm()["name"])),
                         size_hint_y=None, height=dp(56), font_size=sp(18)))
        for key, tkey, locked in MENU_KEYS:
            label = tr(tkey)
            t = label + ("   [color=#c0392b][b]PRO[/b][/color]" if (locked and not self.pro) else "")
            bt = Btn(text=t, background_color=(.93, .94, 1, 1) if key != self.cur else (.82, .85, 1, 1), color=(.1, .1, .3, 1))
            bt.bind(on_release=lambda x, k=key: (mv.dismiss(), self.show(k)))
            b.add_widget(bt)
        b.add_widget(Widget())
        mv.add_widget(b)
        mv.open()

    def on_key(self, window, key, *a):
        if key == 27:
            if self.cur != "dash":
                self.show("dash")
                return True
        return False

    def upsell(self, feat=""):
        b = BoxLayout(orientation="vertical", spacing=dp(6))
        b.add_widget(Lbl(text=tr("upsell_msg", feat, PRO_ORIGINAL_PRICE_TEXT, PRO_PRICE_TEXT), valign="top"))
        k, w, c = Btn(text=tr("enter_key")), Btn(text=tr("buy_key"), background_color=GREEN), \
            Btn(text=tr("later"), background_color=GREY)
        for x in (k, w, c):
            b.add_widget(x)
        p = popup(tr("pro_feature"), b, 390)
        k.bind(on_release=lambda *a: (p.dismiss(), self.show("lic")))
        w.bind(on_release=lambda *a: (p.dismiss(), self.buy()))
        c.bind(on_release=p.dismiss)

    def buy(self):
        msg_txt = "Hello, I want to buy VyaparBill Pro (%s, offer %s)." % (PRO_ORIGINAL_PRICE_TEXT, PRO_PRICE_TEXT)
        open_url("https://wa.me/%s?text=%s" % (SELLER_WHATSAPP, quote(msg_txt)))

    def deactivate(self):
        self.db.set("key", "")
        self.db.set("key_exp", "")
        self.pro = license_status(self.db)[0]
        self.refresh_badge()
        self.show("dash")

    def edit_firm(self, f, cb=None, basic=False):
        fields = [("name", "Firm Name", "text")]
        if not basic:
            fields += [("gst_on", "Registration", "spin", ["Non-GST (Cash Memo)", "GST Registered"]),
                       ("gstin", "GSTIN", "text")]
        fields += [("state", "State", "spin", STATES)]
        if not basic:
            fields += [("prefix", "Invoice Prefix", "text")]
        fields += [("phone", "Phone", "text"), ("upi", "UPI ID", "text"), ("address", "Address", "text"),
                   ("terms", "Terms & Conditions", "text")]
        init = dict(f)
        if not f:
            init["state"] = "Delhi"
        if f:
            init["gst_on"] = "GST Registered" if f["gst_on"] else "Non-GST (Cash Memo)"

        def ok(d):
            if not d["name"]:
                msg("Firm", tr("name_req"))
                return False
            gst_on = 1 if d.get("gst_on", "").startswith("GST") else (f.get("gst_on", 0) if basic else 0)
            if gst_on and not d.get("gstin", f.get("gstin", "")):
                msg("Firm", "GSTIN is required for a GST Registered firm.")
                return False
            v = (d["name"], gst_on, d.get("gstin", f.get("gstin", "")).upper(), d["state"],
                 d.get("prefix", f.get("prefix", "INV")) or "INV", d["phone"], d["upi"], d["address"], d["terms"])
            if f:
                self.db.x("UPDATE firms SET name=?,gst_on=?,gstin=?,state=?,prefix=?,phone=?,upi=?,address=?,terms=? WHERE id=?",
                          v + (f["id"],))
            else:
                self.db.x("INSERT INTO firms(name,gst_on,gstin,state,prefix,phone,upi,address,terms) VALUES(?,?,?,?,?,?,?,?,?)", v)
            if cb:
                cb()
            elif self.cur == "dash":
                self.show("dash")

        form("Firm Details", fields, ok, init)

    def bill_data(self, bid):
        b = self.db.row("SELECT * FROM bills WHERE id=?", (bid,))
        lines = self.db.q("SELECT * FROM bill_items WHERE bill_id=? ORDER BY id", (bid,))
        return b, lines, json.loads(b["firm_json"])

    def share_bill_text(self, bid):
        try:
            b, lines, firm = self.bill_data(bid)
            pays = self.db.q("SELECT * FROM payments WHERE bill_id=? ORDER BY id", (bid,))
            share_text(bill_text(b, lines, firm, pays))
        except Exception as e:
            msg("Share Error", str(e), 300)

    def payments_popup(self, bid, cb=None):
        db = self.db
        b0 = db.row("SELECT * FROM bills WHERE id=?", (bid,))
        if not b0 or b0["kind"] not in SALE:
            return msg(tr("pay_btn"), "Payments are not applicable on Estimate / Challan.", 220)
        box = BoxLayout(orientation="vertical", spacing=dp(6))
        info = Lbl(text="", size_hint_y=None, height=dp(70), valign="top")
        box.add_widget(info)
        box.add_widget(Lbl(text="[b]%s[/b]" % tr("pay_record"), size_hint_y=None, height=dp(22), font_size=sp(12)))
        sv, g = scroll_list(2)
        box.add_widget(sv)
        amt = TI(hint_text=tr("amount_lbl"), input_filter="float")
        mode = Sp(text="Cash", values=["Cash", "UPI", "Card", "Bank"], size_hint_x=.35)
        note = TI(hint_text=tr("note_lbl"))
        r1 = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(4))
        pdt = DateField(value=date.today().isoformat(), size_hint_x=.65)
        r1.add_widget(mode)
        r1.add_widget(pdt)
        full = Btn(text="Fill Full Balance", background_color=ACCENT_TEAL)
        add = Btn(text=tr("save"), background_color=GREEN)
        close = Btn(text=tr("close"), background_color=GREY)
        for x in (amt, r1, note, full, add, close):
            box.add_widget(x)
        p = popup(tr("pay_btn"), box, 680)

        def render():
            b = db.row("SELECT * FROM bills WHERE id=?", (bid,))
            info.text = "[b]%s[/b]  %s\nTotal Rs %.2f     %s Rs %.2f\n%s" % (
                b["no"], escape_markup(b["cname"] or tr("cash_cust")), b["total"], tr("received_lbl"), b["paid"],
                ("[b][color=#c0392b]%s Rs %.2f[/color][/b]" % (tr("due_lbl"), b["due"])) if b["due"] > 0.005
                else ("[b][color=#1e8e4e]%s[/color][/b]" % tr("fully_paid")))
            g.clear_widgets()
            for pm in db.q("SELECT * FROM payments WHERE bill_id=? ORDER BY id", (bid,)):
                r = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(4))
                r.add_widget(Lbl(text="%s  %s  [b]Rs %.2f[/b]  %s" % (pm["d"], pm["mode"], pm["amount"],
                                                                     escape_markup(pm["note"] or "")), font_size=sp(12)))
                x = Btn(text="X", size_hint_x=None, width=dp(36), height=dp(34), background_color=RED)
                x.bind(on_release=lambda i, pid=pm["id"]: confirm(
                    tr("del_btn"), "Delete this payment record?",
                    lambda: (delete_payment(db, pid), render(), cb() if cb else None)))
                r.add_widget(x)
                g.add_widget(r)
            if not g.children:
                g.add_widget(Lbl(text=tr("no_pay_yet"), size_hint_y=None, height=dp(30), font_size=sp(12)))
            if b["due"] <= 0.005:
                full.disabled = add.disabled = True
            else:
                full.disabled = add.disabled = False

        def do_full(*a):
            b = db.row("SELECT due FROM bills WHERE id=?", (bid,))
            amt.text = fmt(b["due"])

        def do_add(*a):
            err = add_payment(db, bid, amt.text, mode.text, note.text.strip(), pdt.value)
            if err:
                return msg(tr("pay_btn"), err, 260)
            amt.text = ""
            note.text = ""
            render()
            if cb:
                cb()

        full.bind(on_release=do_full)
        add.bind(on_release=do_add)
        close.bind(on_release=p.dismiss)
        render()

    def view_bill(self, bid, thermal=False):
        if thermal and not self.pro:
            return self.upsell("80mm Thermal Print")
        b, lines, firm = self.bill_data(bid)
        pays = self.db.q("SELECT * FROM payments WHERE bill_id=? ORDER BY id", (bid,))
        E = escape_markup
        sale = b["kind"] in SALE
        gstmode = bool(firm.get("gst_on")) and b["kind"] in ("GST Invoice", "Estimate")
        inter = (b["igst"] or 0) > 0
        title = {"GST Invoice": "TAX INVOICE", "Cash Memo": "CASH MEMO / BILL OF SUPPLY",
                 "Estimate": "ESTIMATE / QUOTATION", "Challan": "DELIVERY CHALLAN"}[b["kind"]]

        paper = Sheet(bg=(1, 1, 1, 1), rad=0, orientation="vertical", size_hint_y=None, padding=dp(12), spacing=dp(0))
        paper.bind(minimum_height=paper.setter("height"))
        fs = sp(11) if thermal else sp(12)

        def line(text, h=22, **k):
            k.setdefault("font_size", fs)
            paper.add_widget(Cell(border=False, text=text, size_hint_y=None, height=dp(h), **k))

        def hrow(cells, h, fills=None):
            r = BoxLayout(size_hint_y=None, height=dp(h))
            for i, (t, w, al) in enumerate(cells):
                r.add_widget(Cell(text=t, size_hint_x=w, halign=al, font_size=sp(11),
                                  fill=(fills[i] if fills else None)))
            paper.add_widget(r)

        line("[b]%s[/b]" % E(firm["name"]), 34, font_size=sp(19), halign="center")
        if firm.get("address"):
            line(E(firm["address"]), 32, halign="center", font_size=sp(11))
        info = []
        if firm.get("phone"):
            info.append("Ph: " + firm["phone"])
        if firm.get("gst_on") and firm.get("gstin"):
            info.append("GSTIN: " + firm["gstin"])
        if info:
            line(E("   ".join(info)), 22, halign="center", font_size=sp(11))
        paper.add_widget(Cell(text="[b]%s[/b]" % title, size_hint_y=None, height=dp(32), halign="center",
                              font_size=sp(14), fill=(.88, .9, 1, 1)))
        left = "[b]Bill To:[/b] %s" % E(b["cname"] or tr("cash_cust"))
        for k, lbl in (("cphone", "Phone"), ("cgstin", "GSTIN"), ("caddr", "Address")):
            if b.get(k):
                left += "\n%s: %s" % (lbl, E(b[k]))
        right = "[b]No:[/b] %s\n[b]Date:[/b] %s" % (E(b["no"]), b["d"])
        if b.get("cstate") and gstmode:
            right += "\nPlace of Supply:\n%s" % E(b["cstate"])
        ir = BoxLayout(size_hint_y=None, height=dp(84))
        ir.add_widget(Cell(text=left, size_hint_x=.6, font_size=sp(11), valign="top"))
        ir.add_widget(Cell(text=right, size_hint_x=.4, font_size=sp(11), valign="top"))
        paper.add_widget(ir)
        G = (.92, .92, .94, 1)
        if thermal:
            cols = [("Item", .46, "left"), ("Qty", .16, "center"), ("Rate", .18, "right"), ("Amount", .20, "right")]
        else:
            cols = [("#", .06, "center"), ("Item", .32, "left"), ("Qty", .11, "center"), ("Rate", .15, "right"),
                    ("Disc%", .09, "center"), ("GST%", .09, "center"), ("Amount", .18, "right")]
        hrow([("[b]%s[/b]" % c[0], c[1], c[2]) for c in cols], 28, [G] * len(cols))
        for i, l in enumerate(lines, 1):
            ex = []
            if l.get("hsn") and not thermal:
                ex.append("HSN %s" % l["hsn"])
            if l.get("serial"):
                ex.append("S/N %s" % l["serial"])
            if l.get("warranty"):
                try:
                    till = add_months(date.fromisoformat(b["d"]), int(l["warranty"])).strftime("%d-%m-%Y")
                except Exception:
                    till = "-"
                ex.append("Warranty %d M (till %s)" % (int(l["warranty"]), till))
            name = E(l["name"]) + (("\n[size=10sp][color=#555555]%s[/color][/size]" % E(" | ".join(ex))) if ex else "")
            qty = "%s %s" % (fmt(l["qty"]), E(l.get("unit", "")))
            if thermal:
                vals = [name, qty, "%.2f" % l["rate"], "[b]%.2f[/b]" % l["amount"]]
            else:
                vals = [str(i), name, qty, "%.2f" % l["rate"], fmt(l["disc"]) if l["disc"] else "-",
                        fmt(l["gst"]) if gstmode else "-", "[b]%.2f[/b]" % l["amount"]]
            hrow([(v, c[1], c[2]) for v, c in zip(vals, cols)], 50 if ex else 34)
        rows = []
        if gstmode:
            rows.append(("Taxable Value", "%.2f" % b["taxable"]))
            if inter:
                rows.append(("IGST", "%.2f" % b["igst"]))
            else:
                rows.append(("CGST", "%.2f" % b["cgst"]))
                rows.append(("SGST", "%.2f" % b["sgst"]))
        if b["extra"]:
            rows.append(("Extra Charges", "%.2f" % b["extra"]))
        if b["roundoff"]:
            rows.append(("Round Off", "%.2f" % b["roundoff"]))
        rows.append(("[b]GRAND TOTAL[/b]", "[b]Rs %.2f[/b]" % b["total"]))
        tb = BoxLayout(size_hint_y=None, height=dp(max(64, 24 * len(rows))))
        tb.add_widget(Cell(text="[b]Amount in words:[/b]\n[i]%s[/i]" % inr_words(b["total"]), size_hint_x=.5,
                           font_size=sp(11), valign="top"))
        rb = BoxLayout(orientation="vertical", size_hint_x=.5)
        for a_, v_ in rows:
            rr = BoxLayout()
            rr.add_widget(Cell(text=a_, halign="right", size_hint_x=.55, font_size=sp(11)))
            rr.add_widget(Cell(text=v_, halign="right", size_hint_x=.45, font_size=sp(11)))
            rb.add_widget(rr)
        tb.add_widget(rb)
        paper.add_widget(tb)
        if sale:
            paper.add_widget(Widget(size_hint_y=None, height=dp(10)))
            paper.add_widget(Cell(text="[b]%s[/b]" % tr("pay_record"), size_hint_y=None, height=dp(26),
                                  halign="center", font_size=sp(12), fill=(1, .96, .8, 1)))
            hrow([("[b]Date[/b]", .28, "left"), ("[b]Mode[/b]", .2, "left"), ("[b]Note[/b]", .27, "left"),
                  ("[b]Amount[/b]", .25, "right")], 24, [G] * 4)
            for p_ in pays:
                hrow([(p_["d"], .28, "left"), (E(p_["mode"]), .2, "left"), (E(p_["note"] or ""), .27, "left"),
                      ("%.2f" % p_["amount"], .25, "right")], 24)
            if not pays:
                hrow([(tr("no_pay_yet"), 1, "left")], 24)
            hrow([("[b]%s[/b]" % tr("total_received"), .75, "right"), ("[b]Rs %.2f[/b]" % b["paid"], .25, "right")], 26)
            if b["due"] > 0.005:
                hrow([("[b][color=#c0392b]%s[/color][/b]" % tr("rem_due"), .6, "right"),
                      ("[b][color=#c0392b]Rs %.2f[/color][/b]" % b["due"], .4, "right")], 32, [(1, .88, .88, 1)] * 2)
            else:
                hrow([("[b][color=#1e8e4e]%s[/color][/b]" % tr("fully_paid").upper(), 1, "center")], 30, [(.88, 1, .9, 1)])
            if b.get("refund"):
                hrow([(tr("change_ret"), .75, "right"), ("%.2f" % b["refund"], .25, "right")], 24)
        paper.add_widget(Widget(size_hint_y=None, height=dp(10)))
        if firm.get("upi"):
            line("UPI: %s" % E(firm["upi"]), 22, font_size=sp(11))
        line(E(firm.get("terms") or tr("default_terms")), 34, font_size=sp(10))
        line("[b]For %s[/b]\n\n%s" % (E(firm["name"]), tr("auth_sign")), 56, halign="right", font_size=sp(11))

        sv = ScrollView(size_hint=(1, 1))
        sv.add_widget(paper)
        box = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(4))
        box.add_widget(sv)
        r1 = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
        r2 = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(6))
        b_pdf = Btn(text=tr("pdf_save"))
        b_prn = Btn(text=tr("print_btn"), background_color=ACCENT_TEAL)
        b_shr = Btn(text=tr("share_btn"), background_color=GREEN)
        b_jma = Btn(text=tr("pay_plus"), background_color=AMBER)
        b_mm = Btn(text="A4" if thermal else ("80mm" + ("" if self.pro else " (PRO)")), background_color=(.4, .4, .6, 1))
        b_cls = Btn(text=tr("close"), background_color=GREY)
        for x in (b_pdf, b_prn, b_shr):
            r1.add_widget(x)
        for x in (b_jma, b_mm, b_cls):
            r2.add_widget(x)
        box.add_widget(r1)
        box.add_widget(r2)

        p = popup(("80mm  " if thermal else "Full Page A4  -  ") + b["no"], box, full=True)
        b_pdf.bind(on_release=lambda *a: self.save_pdf(bid, thermal))
        b_prn.bind(on_release=lambda *a: self.print_bill(bid, thermal))
        b_shr.bind(on_release=lambda *a: self.share_bill_text(bid))
        b_jma.bind(on_release=lambda *a: self.payments_popup(bid, lambda: (p.dismiss(), self.view_bill(bid, thermal))))
        b_mm.bind(on_release=lambda *a: (p.dismiss(), self.view_bill(bid, not thermal)))
        b_cls.bind(on_release=p.dismiss)

    def save_pdf(self, bid, thermal=False):
        if thermal and not self.pro:
            return self.upsell("80mm Thermal Print")
        try:
            path = self.pdf(bid, thermal)
        except Exception as e:
            return msg("PDF Error", str(e), 300)
        box = BoxLayout(orientation="vertical", spacing=dp(6))
        box.add_widget(Lbl(text="[b]PDF Saved![/b]\n%s" % escape_markup(path), valign="top"))
        o = Btn(text="Open PDF")
        s_pdf = Btn(text=tr("share_btn") + " PDF", background_color=GREEN)
        c = Btn(text=tr("ok"), background_color=GREY)
        box.add_widget(o)
        box.add_widget(s_pdf)
        box.add_widget(c)
        pp = popup(tr("pdf_save"), box, 370)

        def opn(*a):
            try:
                open_file(path, share=False)
            except Exception as e:
                msg("PDF", "File saved at:\n%s\n(%s)" % (path, e), 320)

        def shr_p(*a):
            try:
                open_file(path, share=True)
            except Exception as e:
                msg("Share PDF", "File saved at:\n%s\n(%s)" % (path, e), 320)

        o.bind(on_release=opn)
        s_pdf.bind(on_release=shr_p)
        c.bind(on_release=pp.dismiss)

    def print_bill(self, bid, thermal=False):
        if thermal and not self.pro:
            return self.upsell("80mm Thermal Print")
        try:
            b, lines, firm = self.bill_data(bid)
            pays = self.db.q("SELECT * FROM payments WHERE bill_id=? ORDER BY id", (bid,))
            android_print(bill_html(b, lines, firm, pays, thermal), "Bill " + b["no"])
        except Exception as e:
            msg(tr("print_btn"), "Direct print unavailable.\n(%s)\n\nPlease use 'Save PDF' and print from your PDF viewer." % e, 340)

    def pdf(self, bid, thermal=False):
        b = self.db.row("SELECT * FROM bills WHERE id=?", (bid,))
        lines = self.db.q("SELECT * FROM bill_items WHERE bill_id=? ORDER BY id", (bid,))
        path = os.path.join(out_dir(), re.sub(r"[^A-Za-z0-9_-]", "_", b["no"]) + ("_80mm" if thermal else "_A4") + ".pdf")
        pays = self.db.q("SELECT * FROM payments WHERE bill_id=? ORDER BY id", (bid,))
        return make_pdf(b, lines, json.loads(b["firm_json"]), path, thermal, pays)

    def show_pdf(self, bid, thermal=False, share=False):
        if thermal and not self.pro:
            return self.upsell("80mm Thermal Print")
        try:
            p = self.pdf(bid, thermal)
        except Exception as e:
            return msg("PDF Error", str(e), 300)
        try:
            open_file(p, share=share)
        except Exception as e:
            msg("PDF Saved", "File saved at:\n%s\n(%s)" % (p, e), 320)


if __name__ == "__main__":
    VyaparApp().run()
