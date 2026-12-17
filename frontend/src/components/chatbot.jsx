import { useState } from "react";

import { sendMessage } from "../services/api";

export default function ChatBot() {

    const [message, setMessage] = useState("");

    const [chat, setChat] = useState([]);

    const [loading, setLoading] = useState(false);

    async function ask() {

        if (!message.trim()) return;

        try {

            setLoading(true);

            const userMessage = message;

            const res = await sendMessage(userMessage);

            setChat(prev => [

                ...prev,

                {

                    user: userMessage,

                    bot: res.data.reply

                }

            ]);

            setMessage("");

        }

        catch (err) {

            console.log(err);

        }

        finally {

            setLoading(false);

        }

    }

    return (

        <div className="chatbot">

            <h2>Enterprise AI Assistant</h2>

            <div className="chat-window">

                {

                    chat.map((c, i) => (

                        <div key={i}>

                            <p>

                                <b>You :</b> {c.user}

                            </p>

                            <p>

                                <b>AI :</b> {c.bot}

                            </p>

                            <hr />

                        </div>

                    ))

                }

            </div>

            <input

                value={message}

                placeholder="Ask anything..."

                onChange={(e) =>

                    setMessage(e.target.value)

                }

                onKeyDown={(e) => {

                    if (e.key === "Enter") {

                        ask();

                    }

                }}

            />

            <button

                onClick={ask}

                disabled={loading}

            >

                {

                    loading

                        ? "Thinking..."

                        : "Send"

                }

            </button>

        </div>

    );

}