import QtQuick

// Words in the plugin's lettering, following the user's text size.
Text {
    required property var theme
    property real size: 26

    color: theme.ink
    font.family: theme.font
    font.pixelSize: size * (look.textScale ?? 1)
    textFormat: Text.PlainText // wiki and file names are other people's words
    elide: Text.ElideRight
}
