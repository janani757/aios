import { useEffect, useState } from "react";
import { getNotifications } from "../services/api";

export default function NotificationPanel() {
    const [notifications, setNotifications] = useState([]);

    useEffect(() => {
        load();

        const timer = setInterval(load, 4000);

        return () => clearInterval(timer);
    }, []);

    async function load() {
        try {
            const res = await getNotifications();

            if (Array.isArray(res.data)) {
                setNotifications(res.data);
            } else if (Array.isArray(res.data?.notifications)) {
                setNotifications(res.data.notifications);
            } else {
                setNotifications([]);
            }
        } catch (error) {
            console.error("Failed to load notifications:", error);
            setNotifications([]);
        }
    }

    return (
        <div className="notification-panel">
            <h3>Notifications</h3>

            {notifications.length === 0 ? (
                <p>No notifications</p>
            ) : (
                notifications.map((n, index) => (
                    <div
                        key={n.id ?? index}
                        className={`notification ${
                            n.severity
                                ? n.severity.toLowerCase()
                                : "info"
                        }`}
                    >
                        <div>
                            <strong>
                                {n.title || n.message || "Notification"}
                            </strong>
                        </div>

                        {n.created && (
                            <small>{n.created}</small>
                        )}
                    </div>
                ))
            )}
        </div>
    );
}