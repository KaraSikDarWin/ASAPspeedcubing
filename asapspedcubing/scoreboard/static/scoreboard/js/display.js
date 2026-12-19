(() => {

    "use strict";

    const meetId = document.body.dataset.meetId;

    if (!meetId) {
        console.error("Не указан ID соревнования");
        return;
    }

    const root = document.documentElement;

    const display = document.getElementById("display");

    const logoPage = document.getElementById("logo-page");
    const logoImage = document.getElementById("logo-image");
    const meetName = document.getElementById("meet-name");

    const groupPage = document.getElementById("group-page");
    const groupTitle = document.getElementById("group-title");

    const participants = document.getElementById("participants");
    const scramblers = document.getElementById("scramblers");

    const scramblersTitle = document.getElementById(
        "scramblers-title"
    );

    const audioGate = document.getElementById("audio-gate");
    const enableAudio = document.getElementById("enable-audio");

    const anonsAudio = document.getElementById("anons-audio");
    const lastAudio = document.getElementById("last-audio");

    let audioEnabled = false;
    let autoScale = true;


    // ========================================
    // Включение звука
    // ========================================

    enableAudio.addEventListener("click", async () => {

        const audioElements = [
            anonsAudio,
            lastAudio
        ];

        const results = await Promise.allSettled(
            audioElements.map(async audio => {

                audio.muted = true;

                try {

                    await audio.play();

                    audio.pause();
                    audio.currentTime = 0;

                } finally {

                    audio.muted = false;
                }
            })
        );

        audioEnabled = true;

        audioGate.hidden = true;

        results.forEach(result => {

            if (result.status === "rejected") {

                console.warn(
                    "Не удалось подготовить звук:",
                    result.reason
                );
            }
        });

        fitContent();
    });


    // ========================================
    // Воспроизведение звуков
    // ========================================

    function playSound(sound) {

        if (!audioEnabled) {
            return;
        }

        const audio = {
            anons: anonsAudio,
            last: lastAudio
        }[sound];

        if (!audio) {
            return;
        }

        anonsAudio.pause();
        lastAudio.pause();

        audio.currentTime = 0;

        audio.play().catch(error => {

            console.error(
                "Ошибка воспроизведения звука:",
                error
            );
        });
    }


    // ========================================
    // Настройки оформления
    // ========================================

    function applySettings(settings) {

        if (!settings) {
            return;
        }

        root.style.setProperty(
            "--background-color",
            settings.background_color ?? "#FFFFFF"
        );

        root.style.setProperty(
            "--text-color",
            settings.text_color ?? "#000000"
        );

        root.style.setProperty(
            "--title-size",
            `${settings.title_font_size ?? 64}px`
        );

        root.style.setProperty(
            "--participant-size",
            `${settings.participant_font_size ?? 48}px`
        );

        root.style.setProperty(
            "--scrambler-size",
            `${settings.scrambler_font_size ?? 40}px`
        );

        root.style.setProperty(
            "--font-family",
            settings.font_family ?? "Arial"
        );

        root.style.setProperty(
            "--font-weight",
            settings.font_weight ?? 700
        );

        root.style.setProperty(
            "--row-spacing",
            `${settings.row_spacing ?? 8}px`
        );

        root.style.setProperty(
            "--text-align",
            settings.text_align ?? "center"
        );

        autoScale = settings.auto_scale ?? true;


        // Фоновое изображение

        if (settings.background_image) {

            document.body.style.backgroundImage =
                `url("${settings.background_image}")`;

        } else {

            document.body.style.backgroundImage = "none";
        }


        // Логотип соревнования

        if (settings.logo) {

            logoImage.src = settings.logo;
            logoImage.hidden = false;

            meetName.hidden = true;

        } else {

            logoImage.hidden = true;
            logoImage.removeAttribute("src");

            meetName.hidden = false;
        }
    }


    // ========================================
    // Отображение заставки
    // ========================================

    function showLogo() {

        groupPage.hidden = true;

        logoPage.hidden = false;
    }


    // ========================================
    // Отображение группы
    // ========================================

    function renderGroup(group) {

        if (!group) {

            showLogo();

            return;
        }

        logoPage.hidden = true;
        groupPage.hidden = false;

        groupTitle.textContent = group.title;

        participants.replaceChildren();
        scramblers.replaceChildren();


        // Участники

        for (const person of group.participants ?? []) {

            const row = document.createElement("div");

            row.className = "participant-row";

            row.textContent =
                `${person.name} — ${person.seat}`;

            participants.appendChild(row);
        }


        // Скрамблёры

        for (const person of group.scramblers ?? []) {

            const row = document.createElement("div");

            row.className = "scrambler-row";

            row.textContent = person.name;

            scramblers.appendChild(row);
        }

        const hasScramblers =
            (group.scramblers ?? []).length > 0;

        scramblersTitle.hidden = !hasScramblers;
        scramblers.hidden = !hasScramblers;
    }


    // ========================================
    // Автоматическое масштабирование
    // ========================================

    function fitContent() {

        root.style.setProperty("--scale", 1);

        if (!autoScale) {
            return;
        }

        const activePage = groupPage.hidden
            ? logoPage
            : groupPage;

        let scale = 1;

        const styles = getComputedStyle(display);

        const availableHeight =
            display.clientHeight
            - parseFloat(styles.paddingTop)
            - parseFloat(styles.paddingBottom);

        const availableWidth =
            display.clientWidth
            - parseFloat(styles.paddingLeft)
            - parseFloat(styles.paddingRight);

        while (

            (
                activePage.scrollHeight > availableHeight ||
                activePage.scrollWidth > availableWidth
            )

            && scale > 0.1

        ) {

            scale *= 0.95;

            root.style.setProperty(
                "--scale",
                scale
            );
        }
    }


    // ========================================
    // WebSocket
    // ========================================

    const socket = new ScoreboardSocket(

        meetId,

        (data) => {

            console.log("WebSocket message:", data);

            if (data.type === "update") {

                if (data.meet_name) {

                    meetName.textContent =
                        data.meet_name;
                }

                applySettings(data.settings);

                renderGroup(data.group);

                requestAnimationFrame(fitContent);

                if (data.sound) {

                    playSound(data.sound);
                }
            }

            if (data.type === "playSound") {

                playSound(data.sound);
            }
        },

        (connected) => {

            console.log(
                connected
                    ? "WebSocket подключён"
                    : "WebSocket отключён"
            );
        }
    );


    // ========================================
    // Изменение размеров окна
    // ========================================

    window.addEventListener(
        "resize",
        fitContent
    );


    // ========================================
    // Полноэкранный режим по клавише F
    // ========================================

    document.addEventListener("keydown", event => {

        if (event.key.toLowerCase() !== "f") {
            return;
        }

        if (!document.fullscreenElement) {

            document.documentElement
                .requestFullscreen()
                .catch(console.error);

        } else {

            document.exitFullscreen()
                .catch(console.error);
        }
    });

    document.addEventListener(
        "fullscreenchange",
        fitContent
    );

    logoImage.addEventListener(
        "load",
        fitContent
    );

})();