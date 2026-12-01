
# ==========================================
# CLOUD DATA ANALYTICS PLATFORM
# Application Configuration
# ==========================================

# 1. Application Information

APP_NAME = "Cloud-Based Data Analytics Platform"

APP_DESCRIPTION = (
    "Upload your dataset and explore meaningful "
    "data insights through automated analytics."
)


# 2. Streamlit Page Configuration

PAGE_TITLE = "Cloud Data Analytics Platform"

PAGE_ICON = "📊"

PAGE_LAYOUT = "wide"


# 3. Dataset Configuration

SUPPORTED_FILE_TYPES = ["csv", "xlsx", "xls"]

MAX_PREVIEW_ROWS = 100


# 4. Analytics Configuration

DEFAULT_CHART_HEIGHT = 450

DECIMAL_PRECISION = 2


# 5. Future AWS Configuration
# These will be used when we integrate AWS.

AWS_REGION = "ap-south-1"

RAW_BUCKET_NAME = ""

PROCESSED_BUCKET_NAME = ""
