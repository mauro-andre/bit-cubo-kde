import QtQuick 2.15

Item {
    id: root
    property int stage

    Rectangle {
        anchors.fill: parent
        color: "#eef3f7"
    }

    Image {
        id: logo
        source: "images/logo.png"
        anchors.centerIn: parent
        sourceSize.width: 220
        sourceSize.height: 60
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
        color: "#c9d6e0"
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: logo.bottom
        anchors.topMargin: 48
    }

    Rectangle {
        id: barFg
        height: barBg.height
        radius: barBg.radius
        color: "#23bdbc"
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
        color: "#5b7285"
        font.pixelSize: 14
        font.bold: true
        font.letterSpacing: 2
    }
}