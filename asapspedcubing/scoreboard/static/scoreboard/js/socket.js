class ScoreboardSocket {

    constructor(meetId, onMessage, onStatus) {

        this.meetId = meetId;
        this.onMessage = onMessage;
        this.onStatus = onStatus;

        this.socket = null;
        this.reconnectDelay = 1000;

        this.connect();
    }

    connect() {

        const protocol =
            window.location.protocol === "https:"
                ? "wss:"
                : "ws:";

        const url =
            `${protocol}//${window.location.host}` +
            `/ws/scoreboard/${this.meetId}/`;

        this.socket = new WebSocket(url);

        this.socket.onopen = () => {

            this.reconnectDelay = 1000;

            this.onStatus?.(true);
        };

        this.socket.onmessage = (event) => {

            try {

                const data = JSON.parse(event.data);

                this.onMessage?.(data);

            } catch (error) {

                console.error(error);
            }
        };

        this.socket.onclose = () => {

            this.onStatus?.(false);

            setTimeout(() => {
                this.connect();
            }, this.reconnectDelay);

            this.reconnectDelay = Math.min(
                this.reconnectDelay * 2,
                10000
            );
        };

        this.socket.onerror = () => {
            this.socket.close();
        };
    }

    send(data) {

        if (
            this.socket &&
            this.socket.readyState === WebSocket.OPEN
        ) {

            this.socket.send(
                JSON.stringify(data)
            );

            return true;
        }

        return false;
    }
}