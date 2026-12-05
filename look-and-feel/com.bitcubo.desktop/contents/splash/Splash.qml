import QtQuick 2.15

Item {
    id: root
    property int stage

    Rectangle {
        anchors.fill: parent
        color: "#060c11"
    }

    Image {
        id: logo
        source: "images/logo.png"
        anchors.centerIn: parent
        sourceSize.width: 160
        sourceSize.height: 160
        fillMode: Image.PreserveAspectFit
        smooth: true

        SequentialAnimation on opacity {
            loops: Animation.Infinite
            NumberAnimation { from: 0.85; to: 1.0; duration: 1200; easing.type: Easing.InOutQuad }
            NumberAnimation { from: 1.0; to: 0.85; duration: 1200; easing.type: Easing.InOutQuad }
        }
    }

    Rectangle {
        id: barBg
        width: Math.min(360, parent.width / 3)
        height: 4
        radius: 2
        color: "#14212e"
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: logo.bottom
        anchors.topMargin: 48
    }

    Rectangle {
        id: barFg
        height: barBg.height
        radius: barBg.radius
        color: "#1ecdbc"
        anchors.left: barBg.left
        anchors.top: barBg.top
        width: barBg.width * Math.max(0.04, Math.min(1, stage / 6))
        Behavior on width { NumberAnimation { duration: 250; easing.type: Easing.OutCubic } }
    }

    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: barBg.bottom
        anchors.topMargin: 18
        text: "Bit Cubo OS"
        color: "#8fa6b8"
        font.pixelSize: 14
        font.bold: true
        font.letterSpacing: 2
    }
}