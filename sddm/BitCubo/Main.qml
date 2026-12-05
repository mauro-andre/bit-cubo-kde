import QtQuick 2.15
import QtQuick.Layouts 1.15
import SddmComponents 2.0

Rectangle {
    id: root
    anchors.fill: parent
    color: "#060c11"

    Image {
        anchors.fill: parent
        source: config.background
        fillMode: Image.PreserveAspectCrop
        smooth: true
    }

    ColumnLayout {
        anchors.centerIn: parent
        spacing: 14
        width: 360

        Image {
            Layout.alignment: Qt.AlignHCenter
            source: config.logo
            sourceSize.width: 140
            sourceSize.height: 140
            fillMode: Image.PreserveAspectFit
        }

        Text {
            Layout.alignment: Qt.AlignHCenter
            text: "Bit Cubo OS"
            color: "#d7e3ec"
            font.pixelSize: 22
            font.bold: true
        }

        TextBox {
            id: user
            Layout.fillWidth: true
            name: "user"
            text: userModel.lastUser
            focus: true
            Keys.onPressed: function(event) {
                if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) password.focus = true;
            }
        }

        TextBox {
            id: password
            Layout.fillWidth: true
            name: "password"
            echoMode: TextInput.Password
            Keys.onPressed: function(event) {
                if (event.key === Qt.Key_Return || event.key === Qt.Key_Enter) doLogin();
            }
        }

        ComboBox {
            id: session
            Layout.fillWidth: true
            model: sessionModel
            textRole: "name"
            currentIndex: sessionModel.lastIndex
        }

        Button {
            Layout.fillWidth: true
            text: "Entrar"
            onClicked: doLogin()
        }

        Text {
            id: err
            Layout.alignment: Qt.AlignHCenter
            color: "#d64545"
            visible: text !== ""
        }
    }

    function doLogin() {
        err.text = "";
        sddm.login(user.text, password.text, session.currentIndex);
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            err.text = "Falha no login";
            password.text = "";
            password.focus = true;
        }
    }
}