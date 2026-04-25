"""
Utils - Theme
Color palette and styling constants matching the AttendPro design
"""

# Primary palette
TEAL        = "#0D9E8A"
TEAL_DARK   = "#0B8A78"
TEAL_LIGHT  = "#E1F5F2"
TEAL_PALE   = "#C8EDE8"
 
ORANGE      = "#F97316"
ORANGE_LIGHT= "#FFF7ED"
 
RED         = "#EF4444"
RED_LIGHT   = "#FEF2F2"
 
PURPLE      = "#8B5CF6"
GREEN       = "#22C55E"
BLUE        = "#3B82F6"
PINK        = "#EC4899"


# Backgrounds
BG_MAIN     = "#E2EAF2"   # page background gradient base
BG_SIDEBAR  = "#D6E4EE"   # sidebar
BG_CARD     = "#FFFFFF"   # card surface
BG_INPUT    = "#F4F8FB"   # input / detail box
BG_WHITE    = "#FFFFFF"
BG_ROW_ALT  = "#F8FAFC"   # <--- ADD THIS LINE (a very light alternate row color)
BG_MAIN     = "#E2EAF2"   
BG_SIDEBAR  = "#CDE0E9"   # Updated to match the soft blue in your photo
BG_CARD     = "#FFFFFF"
BG_ROW_ALT  = "#F1F5F9"   # Added this to fix the Dashboard crash

# Text
TEXT_DARK   = "#1A2A36"
TEXT_MID    = "#4A6070"
TEXT_MUTED  = "#8AA0B0"
TEXT_WHITE  = "#FFFFFF"

# Border
BORDER      = "#D0DDE8"

# Fonts
FONT_FAMILY = "Segoe UI"       # Windows; falls back gracefully on macOS/Linux

FONT_TITLE  = (FONT_FAMILY, 22, "bold")
FONT_H2     = (FONT_FAMILY, 16, "bold")
FONT_H3     = (FONT_FAMILY, 13, "bold")
FONT_BODY   = (FONT_FAMILY, 11)
FONT_SMALL  = (FONT_FAMILY, 10)
FONT_TINY   = (FONT_FAMILY, 9)
FONT_STAT   = (FONT_FAMILY, 28, "bold")
FONT_LABEL  = (FONT_FAMILY, 10, "bold")
FONT_BADGE  = (FONT_FAMILY, 9,  "bold")
FONT_BTN    = (FONT_FAMILY, 11, "bold")
FONT_NAV    = (FONT_FAMILY, 11, "bold")
FONT_LOGO   = (FONT_FAMILY, 18, "bold")

# Status badge colors  (bg, fg)
STATUS_COLORS = {
    "Present":  (GREEN,  TEXT_WHITE),
    "Late":     (ORANGE, TEXT_WHITE),
    "Absent":   (RED,    TEXT_WHITE),
    "Pending":  (ORANGE, TEXT_WHITE),
    "Approved": (TEAL,   TEXT_WHITE),
    "Rejected": (RED,    TEXT_WHITE),
    "Active":   (GREEN,  TEXT_WHITE),
    "Inactive": (TEXT_MUTED, TEXT_WHITE),
}
