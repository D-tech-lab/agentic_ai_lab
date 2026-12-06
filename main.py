# E:\agentic_ai_lab\main.py
from voice.tts import speak
from core.agent import Agent
from safety.guard import try_control

def main() -> None:
    agent = Agent()
    print("Spark: Spark online, What can i help you with?")
    speak("Spark online, What can i help you with?")

    try:
        while True:
            user_input = input("\nYou: ").strip()
            if user_input.lower() in ("exit", "quit"):
                speak("Goodbye.")
                break
            if not user_input:
                continue

            control_result = try_control(user_input)
            if control_result:
                print(f"\nSpark: {control_result}")
                speak(control_result)
                continue

            answer = agent.respond(user_input)
            print(f"\nSpark: {answer}")
            speak(answer)

    except KeyboardInterrupt:
        speak("Interrupted. Goodbye.")

if __name__ == "__main__":
    main()