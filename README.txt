This is my open source stimuli folder for esquared. I put this on GitHub, so that I can call the audio vars in my script.

/images
- all my images for my task

/voiceClips
- has all the files/code you need to generate audio with https://elevenlabs.io (including all files listed below)

instructions_generate_audio.txt
- instructions for how to run the generate audio files

audioFileNames.xlsx
- table that includes the var name in my script, the audio file name, and the text that the audio is saying

generate_audio_fixedVars.py
- generates trial-level audio (names, amounts, resources); output: audio/fixedVars/
  - references the trial var names from audioFileNames.xlsx

/fixedVars: all fixed audio files 

generate_audio_dynamicVars.py
- generates trial-level audio for trials with audio that changes based on condition (e.g., "Look! [name] gave you [amount] [bugs/candy]! How do you feel?").
  - includes places to put in the vars that change (e.g., I have the dictator and receiver names)
  - functions for specific instances of text changes (e.g., plural for candy -- candies, not candy)
  - references the trial var names from audioFileNames.xlsx

/dynamicVars: all dynamic audio files 

generate_timestamps.py
- creates specific timestamps for parts of my audio that I want to animate. I used claude a lot for this, but I'd basically tell it things like "add a timestamp for the emotion instructions trial where each time an emotion word is said, the equivalent word is bolded on the screen in a fun color"

make_timestamp_checker.py 
 - creates a GUI for me to check the timestamps for my buttons because some of them were bad
 
  
generate_instructions.py
- generates instruction screens + emotion test audio; output: audio_instructions/en/


key
- API key for my eleven labs. I believe you should be able to use this to generate audio clips using my voice. You need to call this when you run the generate audio script (look at instructions_generate_audio.txt)
