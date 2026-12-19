document.addEventListener("DOMContentLoaded", () => {

    const control = document.getElementById("control");

    if (!control) {
        return;
    }

    const meetId = control.dataset.meetId;

    const currentPage = document.getElementById(
        "current-page"
    );

    const connectionStatus = document.getElementById(
        "connection-status"
    );

    const showLogoButton = document.getElementById(
        "show-logo"
    );

    if (
        !meetId ||
        !currentPage ||
        !connectionStatus ||
        !showLogoButton
    ) {
        console.error(
            "Отсутствуют необходимые элементы панели управления"
        );
        return;
    }

    let activeGroupId = null;
    let connected = false;


    function updateButtons() {

        document.querySelectorAll(".dropoff")
            .forEach(button => {

                button.disabled = !connected;
            });

        document.querySelectorAll(".last-call")
            .forEach(button => {

                const id = Number(
                    button.dataset.groupId
                );

                button.disabled =
                    !connected || id !== activeGroupId;
            });

        showLogoButton.disabled = !connected;
    }


    const socket = new ScoreboardSocket(

        meetId,

        (data) => {

            if (data.type === "error") {

                alert(data.message);

                return;
            }

            if (data.type !== "update") {
                return;
            }

            activeGroupId = data.group?.id ?? null;

            currentPage.textContent =
                data.group?.title ?? "Заставка";

            document.querySelectorAll(".group-card")
                .forEach(card => {

                    const active =
                        Number(card.dataset.groupId)
                        === activeGroupId;

                    card.classList.toggle(
                        "border-success",
                        active
                    );

                    card.classList.toggle(
                        "bg-success-subtle",
                        active
                    );
                });

            updateButtons();
        },

        (status) => {

            connected = status;

            connectionStatus.textContent = status
                ? "Соединение установлено"
                : "Соединение потеряно. Переподключение...";

            connectionStatus.className = status
                ? "alert alert-success"
                : "alert alert-danger";

            updateButtons();
        }
    );


    document.querySelectorAll(".dropoff")
        .forEach(button => {

            button.addEventListener("click", () => {

                socket.send({
                    type: "selectPage",
                    group_id: Number(
                        button.dataset.groupId
                    )
                });
            });
        });


    document.querySelectorAll(".last-call")
        .forEach(button => {

            button.addEventListener("click", () => {

                socket.send({
                    type: "playSound",
                    sound: "last",
                    group_id: Number(
                        button.dataset.groupId
                    )
                });
            });
        });


    showLogoButton.addEventListener("click", () => {

        socket.send({
            type: "showLogo"
        });
    });


    updateButtons();

});