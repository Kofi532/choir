from django.shortcuts import render
from music21 import stream, note, chord, meter, clef, layout
import music21
import io
import json
import re
from music21 import stream, clef, note, pitch


def homey(request):

    def get_hymn_notes(file_path, hymn_number):
        """
        Retrieves the 'Notes' content for a specific hymn title.
        Example hymn_number: 'mhb105'
        """
        try:
            with open(file_path, 'r') as file:
                data = json.load(file)
                
                # Iterate through the list to find the matching title
                for hymn in data:
                    if hymn.get("title") == hymn_number:
                        return hymn.get("Notes")

                return f"Hymn {hymn_number} not found."
                
        except FileNotFoundError:
            return "Error: The file path provided was not found."
        except json.JSONDecodeError:
            return "Error: Failed to decode JSON. Check file formatting."

    # Your specific file path
    path = r"C:\Users\Asamoah\Desktop\kofi\aseda_a\adom\static\hymns.json"

    # Example usage:
    hymn_to_find = "mhb105"
    notes = get_hymn_notes(path, hymn_to_find)

    print(f"Notes for {hymn_to_find}:")
    print(notes)
    note_bank = notes

    def normalize_music_durations(data):
        final_result = []
        
        for sublist in data:
            # Convert strings like 'F4 1.0' into lists like ['F4', 1.0]
            parsed_notes = []
            for item in sublist:
                note, duration = item.rsplit(' ', 1)
                parsed_notes.append([note, float(duration)])
                
            current_working_notes = parsed_notes
            
            # Process the current group until all surplus is handled
            while current_working_notes:
                durations = [n[1] for n in current_working_notes]
                min_dur = min(durations)
                max_dur = max(durations)
                
                # If all durations are already the same
                if min_dur == max_dur:
                    final_result.append([f"{n[0]} {n[1]}" for n in current_working_notes])
                    break
                else:
                    # Create the normalized sublist using the minimum duration
                    normalized_sublist = []
                    surplus_list = []
                    
                    for note, dur in current_working_notes:
                        normalized_sublist.append(f"{note} {min_dur}")
                        
                        # Calculate remaining duration for the next sublist
                        remainder = dur - min_dur
                        if remainder > 0:
                            surplus_list.append([note, remainder])
                    
                    final_result.append(normalized_sublist)
                    # The surplus becomes the notes for the next iteration
                    current_working_notes = surplus_list
                    
        return final_result

    music_data = note_bank

    result = normalize_music_durations(music_data)

    # Print result
    for sub in result:
        print(sub)

    music_hat = result


    raw_data = music_hat # Assuming this is your list of lists

    music_data = []

    for group in raw_data:
        notes_only = []
        duration = 1.0 
        
        for item in group:
            parts = item.split()
            
            # FIX: Keep the note string intact to preserve sharps (#) and flats (-)
            # Only use .replace() if there is a specific non-musical character you need to kill
            note = parts[0] 
            notes_only.append(note)
            
            # Extract duration
            duration = float(parts[1])
            
        music_data.append((notes_only, duration))

    import pprint
    pprint.pprint(music_data)
    music_is = music_data



    from music21 import stream, note, chord, meter, clef, key

    score = stream.Score()





    # Setup Staves
    top_staff = stream.Part()
    top_staff.append(clef.TrebleClef())
    bottom_staff = stream.Part()
    bottom_staff.append(clef.BassClef())





    ##start up

    music_data = music_is[:15]

    for pitches, dur in music_data:
        treble_notes = []
        bass_notes = []
        
        for p in pitches:
            # Convert string to a pitch object to check its octave
            pitch_obj = note.Pitch(p)
            
            # If the note is lower than C4 (Middle C), send to bass staff
            if pitch_obj.ps < 60: # 60 is the MIDI number for C4
                bass_notes.append(p)
            else:
                treble_notes.append(p)
        
        # Add to Treble Staff (as Chord or Note)
        if treble_notes:
            c_upper = chord.Chord(treble_notes)
            c_upper.quarterLength = dur
            top_staff.append(c_upper)
            
        # Add to Bass Staff (as Chord or Note)
        if bass_notes:
            c_lower = chord.Chord(bass_notes)
            c_lower.quarterLength = dur
            bottom_staff.append(c_lower)

    # Clean up measures and assemble
    top_staff.makeMeasures(inPlace=True)
    bottom_staff.makeMeasures(inPlace=True)
    score.insert(0, top_staff)
    score.insert(0, bottom_staff)



# 7. Assemble the score
    score = stream.Score()
    score.insert(0, top_staff)
    score.insert(0, bottom_staff)

    out_xml = score.write('musicxml') 
    
    # Read the content of the file music21 just created
    with open(out_xml, 'r', encoding='utf-8') as f:
        xml_content = f.read()
        
    # Clean up: delete the temporary file music21 created on your disk
    import os
    if os.path.exists(out_xml):
        os.remove(out_xml)
    # --- THE FIX ENDS HERE ---

    return render(request, 'school_app/home.html', {'xml_data': xml_content})




import os
import json
from django.shortcuts import render
from music21 import stream, note, chord, clef

def homey(request):
    # 1. File Path Configuration
    # Note: Using 'hymns.json' as per your original path, 
    # but you can change this to 'sample.json' if needed.
    path = r"C:\Users\Asamoah\Desktop\kofi\aseda_a\adom\static\hymns.json"
    hymn_to_find = "mhb444" 
    
    # Initialize context with default values
    context = {
        'hymn_title': hymn_to_find,
        'error': None,
        'tune': None,
        'key_signature': None,
    }

    # 2. Extract Data from JSON
    try:
        with open(path, 'r', encoding='utf-8') as file:
            data = json.load(file)
            
            # Find the specific hymn dictionary
            target_hymn = next((item for item in data if item.get("title") == hymn_to_find), None)
            
            if target_hymn:
                # This automatically adds 'Tune', 'Key', and other JSON fields to context
                context.update(target_hymn)
                
                # Explicitly mapping for clarity in template if keys differ
                context['tune'] = target_hymn.get("Tune")
                context['key_signature'] = target_hymn.get("Key")
                
                note_bank = target_hymn.get("Notes", [])
            else:
                context['error'] = f"Hymn {hymn_to_find} not found."
                return render(request, 'school_app/home.html', context)
                
    except (FileNotFoundError, json.JSONDecodeError) as e:
        context['error'] = f"File error: {str(e)}"
        return render(request, 'school_app/home.html', context)

    # 3. Logic: Normalize Music Durations
    def normalize_music_durations(data):
        final_result = []
        for sublist in data:
            parsed_notes = []
            for item in sublist:
                try:
                    note_val, duration = item.rsplit(' ', 1)
                    parsed_notes.append([note_val, float(duration)])
                except ValueError:
                    continue
                
            current_working_notes = parsed_notes
            while current_working_notes:
                durations = [n[1] for n in current_working_notes]
                min_dur = min(durations)
                
                normalized_sublist = []
                surplus_list = []
                for n_val, dur in current_working_notes:
                    normalized_sublist.append(f"{n_val} {min_dur}")
                    remainder = dur - min_dur
                    if remainder > 0:
                        surplus_list.append([n_val, remainder])
                
                final_result.append(normalized_sublist)
                current_working_notes = surplus_list
        return final_result

    music_hat = normalize_music_durations(note_bank)

    # 4. Logic: Parse for Music21
    music_data = []
    for group in music_hat:
        notes_only = []
        duration = 1.0
        for item in group:
            parts = item.split()
            if len(parts) >= 2:
                notes_only.append(parts[0])
                duration = float(parts[1])
        music_data.append((notes_only, duration))
    music_is = music_data


    from music21 import stream, note, chord, clef, key

    # 1. Define the Key Mapping
    # music21 Key objects automatically handle the number of sharps/flats
    key_map = {
        "A major": key.Key('A'),
        "A- major": key.Key('A-'),
        "B- major": key.Key('B-'),
        "C major": key.Key('C'),
        "C# major": key.Key('C#'),
        "D major": key.Key('D'),
        "E major": key.Key('E'),
        "E- major": key.Key('E-'),
        "F major": key.Key('F'),
        "G major": key.Key('G'),
        "a minor": key.Key('a'),
        "b minor": key.Key('b'),
        "c minor": key.Key('c'),
        "d minor": key.Key('d'),
        "e minor": key.Key('e'),
        "f minor": key.Key('f'),
        "g minor": key.Key('g')
    }


    def create_score_with_key(selected_key_name, music_data):
        score = stream.Score()
        
        # Get the key object from our map
        current_key = key_map.get(selected_key_name, key.Key('C')) # Default to C Major

        # Setup Staves
        top_staff = stream.Part()
        top_staff.append(clef.TrebleClef())
        top_staff.append(current_key) 

        bottom_staff = stream.Part()
        bottom_staff.append(clef.BassClef())
        bottom_staff.append(current_key)

        # Process Music Data
        for pitches, dur in music_data:
            treble_notes = []
            bass_notes = []
            
            for p in pitches:
                pitch_obj = note.Pitch(p)
                # Split by Middle C (MIDI 60)
                if pitch_obj.ps < 60: 
                    bass_notes.append(p)
                else:
                    treble_notes.append(p)
            
            # Add to Treble
            if treble_notes:
                c_upper = chord.Chord(treble_notes)
                c_upper.quarterLength = dur
                top_staff.append(c_upper)
                
            # Add to Bass
            if bass_notes:
                c_lower = chord.Chord(bass_notes)
                c_lower.quarterLength = dur
                bottom_staff.append(c_lower)

        # Clean up and Assemble
        top_staff.makeMeasures(inPlace=True)
        bottom_staff.makeMeasures(inPlace=True)
        
        score.insert(0, top_staff)
        score.insert(0, bottom_staff)
        
        return score

    # Example usage: Generate an E- major score
    my_score = create_score_with_key(context['key_signature'], music_is[:10])
    # my_score.show()




    # 6. Export XML and Clean up
    out_xml = my_score.write('musicxml') 
    try:
        with open(out_xml, 'r', encoding='utf-8') as f:
            xml_content = f.read()
        if os.path.exists(out_xml):
            os.remove(out_xml)
    except Exception:
        xml_content = ""

    # 7. Final Context Update
    context['xml_data'] = xml_content
    context['progression_json'] = json.dumps(music_is)
    



    
    return render(request, 'school_app/home.html', context)

def academics(request):
    programs = [
        {'title': 'Kindergarten', 'description': 'Early childhood education for ages 3-5'},
        {'title': 'Primary School', 'description': 'Grades 1-6 with comprehensive curriculum'},
        {'title': 'JHS Program', 'description': 'Junior High School preparation'},
    ]
    return render(request, 'school_app/academics.html', {'programs': programs})

def news_list(request):
    news_items = [
        {'title': 'School Reopening Announcement', 'date': '2025-01-15', 'summary': 'Important information about the new academic year'},
        {'title': 'Sports Day Results', 'date': '2025-01-10', 'summary': 'Celebrating our young athletes achievements'},
        {'title': 'Science Fair Winners', 'date': '2025-01-05', 'summary': 'Congratulations to our brilliant science students'},
    ]
    return render(request, 'school_app/news_list.html', {'news_items': news_items})

def contact(request):
    return render(request, 'school_app/contact.html')


import json
import os
from django.shortcuts import render
from music21 import stream, note, chord, clef, key

def homes(request):
    # Update this path to your actual JSON location
    path = r"C:\Users\Asamoah\Desktop\kofi\aseda_a\adom\static\hymns.json"
    
    # 1. Get the hymn ID from the URL (e.g., /?hymn=mhb444)
    hymn_to_find = request.GET.get('hymn', 'mhb444') # Default to mhb444 if none selected

    # 2. Load the JSON data
    try:
        with open(path, 'r', encoding='utf-8') as file:
            all_data = json.load(file)
            
        # Find the specific hymn
        target_hymn = next((item for item in all_data if item.get("title") == hymn_to_find), None)
        
        if not target_hymn:
            # Fallback to the first hymn if the requested one isn't found
            target_hymn = all_data[0]
            hymn_to_find = target_hymn.get("title")

    except (FileNotFoundError, json.JSONDecodeError) as e:
        return render(request, 'school_app/home.html', {'error': f"Data error: {str(e)}"})

    # 3. Processing Logic (Notes & Music21)
    note_bank = target_hymn.get("Notes", [])
    
    def normalize_music_durations(data):
        final_result = []
        for sublist in data:
            parsed_notes = []
            for item in sublist:
                try:
                    note_val, duration = item.rsplit(' ', 1)
                    parsed_notes.append([note_val, float(duration)])
                except ValueError: continue
            current_working_notes = parsed_notes
            while current_working_notes:
                durations = [n[1] for n in current_working_notes]
                min_dur = min(durations)
                normalized_sublist = []
                surplus_list = []
                for n_val, dur in current_working_notes:
                    normalized_sublist.append(f"{n_val} {min_dur}")
                    remainder = dur - min_dur
                    if remainder > 0:
                        surplus_list.append([n_val, remainder])
                final_result.append(normalized_sublist)
                current_working_notes = surplus_list
        return final_result

    music_hat = normalize_music_durations(note_bank)
    music_is = []
    for group in music_hat:
        notes_only = []
        duration = 1.0
        for item in group:
            parts = item.split()
            if len(parts) >= 2:
                notes_only.append(parts[0]); duration = float(parts[1])
        music_is.append((notes_only, duration))

    # --- Music21 Scoring ---
    key_map = {
        "A major": key.Key('A'), "A- major": key.Key('A-'), "B- major": key.Key('B-'),
        "C major": key.Key('C'), "C# major": key.Key('C#'), "D major": key.Key('D'),
        "E major": key.Key('E'), "E- major": key.Key('E-'), "F major": key.Key('F'),
        "G major": key.Key('G')
    }

    my_score = stream.Score()
    current_key = key_map.get(target_hymn.get("Key"), key.Key('C'))
    top = stream.Part(); top.append(clef.TrebleClef()); top.append(current_key)
    bottom = stream.Part(); bottom.append(clef.BassClef()); bottom.append(current_key)

    for pitches, dur in music_is[:12]: # Limit to first few measures for display
        treble, bass = [], []
        for p in pitches:
            if note.Pitch(p).ps < 60: bass.append(p)
            else: treble.append(p)
        if treble:
            c = chord.Chord(treble); c.quarterLength = dur; top.append(c)
        if bass:
            c = chord.Chord(bass); c.quarterLength = dur; bottom.append(c)

    top.makeMeasures(inPlace=True); bottom.makeMeasures(inPlace=True)
    my_score.insert(0, top); my_score.insert(0, bottom)

    out_xml = my_score.write('musicxml')
    with open(out_xml, 'r', encoding='utf-8') as f:
        xml_content = f.read()
    if os.path.exists(out_xml): os.remove(out_xml)

    # 4. Final Context
    context = {
        'all_hymns': all_data,  # Essential for the sidebar
        'hymn_title': hymn_to_find,
        'tune': target_hymn.get("Tune"),
        'key_signature': target_hymn.get("Key"),
        'xml_data': xml_content,
        'progression_json': json.dumps(music_is),
    }
    
    return render(request, 'school_app/home.html', context)


import json
import os
from django.shortcuts import render
from music21 import stream, note, chord, key, clef

def home(request):
    # Update this path to your actual JSON location
    path = r"C:\Users\Asamoah\Desktop\kofi\aseda_a\adom\static\hymns.json"
    
    # 1. Get the hymn ID from the URL
    hymn_to_find = request.GET.get('hymn', 'mhb444') 

    # 2. Load the JSON data
    try:
        with open(path, 'r', encoding='utf-8') as file:
            all_data = json.load(file)
            
        target_hymn = next((item for item in all_data if item.get("title") == hymn_to_find), None)
        
        if not target_hymn:
            target_hymn = all_data[0]
            hymn_to_find = target_hymn.get("title")

    except (FileNotFoundError, json.JSONDecodeError) as e:
        return render(request, 'school_app/home.html', {'error': f"Data error: {str(e)}"})

    # 3. Processing Logic
    note_bank = target_hymn.get("Notes", [])
    
    def normalize_music_durations(data):
        final_result = []
        # Target string to remove
        artifact = "Instr. Pf38174694e739a42c62da322f6bf8e73"
        
        for sublist in data:
            parsed_notes = []
            for item in sublist:
                try:
                    # Remove the unwanted instrument string from the item
                    clean_item = item.replace(artifact, "").strip()
                    
                    note_val, duration = clean_item.rsplit(' ', 1)
                    parsed_notes.append([note_val, float(duration)])
                except ValueError: 
                    continue
            
            current_working_notes = parsed_notes
            while current_working_notes:
                durations = [n[1] for n in current_working_notes]
                min_dur = min(durations)
                normalized_sublist = []
                surplus_list = []
                for n_val, dur in current_working_notes:
                    normalized_sublist.append(f"{n_val} {min_dur}")
                    remainder = dur - min_dur
                    if remainder > 0:
                        surplus_list.append([n_val, remainder])
                final_result.append(normalized_sublist)
                current_working_notes = surplus_list
        return final_result

    music_hat = normalize_music_durations(note_bank)
    music_is = []
    for group in music_hat:
        notes_only = []
        duration = 1.0
        for item in group:
            parts = item.split()
            if len(parts) >= 2:
                notes_only.append(parts[0])
                duration = float(parts[1])
        music_is.append((notes_only, duration))

    # --- Music21 Scoring ---
    key_map = {
        "A major": key.Key('A'), "A- major": key.Key('A-'), "B- major": key.Key('B-'),
        "C major": key.Key('C'), "C# major": key.Key('C#'), "D major": key.Key('D'),
        "E major": key.Key('E'), "E- major": key.Key('E-'), "F major": key.Key('F'),
        "G major": key.Key('G')
    }

    my_score = stream.Score()
    current_key = key_map.get(target_hymn.get("Key"), key.Key('C'))
    top = stream.Part(); top.append(clef.TrebleClef()); top.append(current_key)
    bottom = stream.Part(); bottom.append(clef.BassClef()); bottom.append(current_key)

    for pitches, dur in music_is: 
        treble, bass = [], []
        for p in pitches:
            try:
                if note.Pitch(p).ps < 60: bass.append(p)
                else: treble.append(p)
            except: continue # Skip if pitch parsing fails after cleaning
            
        if treble:
            c = chord.Chord(treble); c.quarterLength = dur; top.append(c)
        if bass:
            c = chord.Chord(bass); c.quarterLength = dur; bottom.append(c)

    top.makeMeasures(inPlace=True); bottom.makeMeasures(inPlace=True)
    my_score.insert(0, top); my_score.insert(0, bottom)


    def clean_note_text(text):
        # This regex looks for "Instr." followed by any non-whitespace characters
        return re.sub(r'Instr\.\s*\S+', '', text).strip()

    def normalize_music_durations(data):
        final_result = []
        for sublist in data:
            parsed_notes = []
            for item in sublist:
                try:
                    # Clean the item before splitting
                    clean_item = clean_note_text(item)
                    note_val, duration = clean_item.rsplit(' ', 1)
                    parsed_notes.append([note_val, float(duration)])
                except ValueError: continue
            # ... (rest of your existing duration logic)
        return final_result

    # --- XML Generation Cleaning ---
    top.partName = ""
    bottom.partName = ""
    
    out_xml = my_score.write('musicxml')
    with open(out_xml, 'r', encoding='utf-8') as f:
        xml_content = f.read()
    # Final sweep of the XML string to remove any leftover instrument tags
    xml_content = re.sub(r'Instr\.\s*\S+', '', xml_content)

    if os.path.exists(out_xml): os.remove(out_xml)
    
    # ... (rest of your context and return)
    # 4. Final Context
    context = {
        'all_hymns': all_data,
        'hymn_title': hymn_to_find,
        'tune': target_hymn.get("Tune"),
        'key_signature': target_hymn.get("Key"),
        'xml_data': xml_content,
        'progression_json': json.dumps(music_is),
    }
    
    return render(request, 'school_app/home.html', context)