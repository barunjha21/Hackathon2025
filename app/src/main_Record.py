import speech_recognition as sr


def speech_to_text():
    # Initialize recognizer
    recognizer = sr.Recognizer()

    # Capture audio from microphone
    with sr.Microphone() as source:
        print("Please speak something...")
        # optional: reduce background noise
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

    try:
        # Recognize speech using Google Web Speech API
        text = recognizer.recognize_google(audio)
        return text
    except sr.UnknownValueError:
        return "Sorry, could not understand the audio"
    except sr.RequestError:
        return "Could not request results; check your internet connection"


# Example usage
if __name__ == "__main__":
    result = speech_to_text()
    print("You said:", result)
