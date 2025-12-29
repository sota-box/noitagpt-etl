import re
import os

def remove_entity(input_str: str, entity_start_pattern: str, entity_end_pattern: str = '') -> str:
    """Removes wiki entities using start and end patterns. 
    Works ONLY if entity_end_pattern first occurence matches entity real end"""
    
    entity_start_pos = input_str.find(entity_start_pattern)
    if entity_start_pos != -1:
        if not entity_end_pattern:
            input_str = input_str[:entity_start_pos]
        else:
            entity_rel_end_pos = input_str[entity_start_pos:].find(entity_end_pattern)
            entity_abs_end_pos = entity_start_pos + entity_rel_end_pos + len(entity_end_pattern)
            input_str = input_str[:entity_start_pos] + input_str[entity_abs_end_pos:]
    return input_str



def process_text(input_str: str) -> str:
    """Make several processing things with current string from wiki txt files.
    Including removing html code, infobox material, gallery png and gifs"""

    # remove infobox material:
    input_str = remove_entity(input_str, entity_start_pattern="{{Infobox material\n", entity_end_pattern="\n}}\n\n")
    
    # remove ##History:
    # occurs only at the end, so remove everything AFTER this tag
    
    ## History\n\n
    input_str = remove_entity(input_str, entity_start_pattern="## History\n\n")



    # remove {{Gallery/start}} {{Gallery/end}} if no youtube links inside:
    infobox_gallery_start_pos = input_str.find("{{Gallery/start}}")
    if infobox_gallery_start_pos != -1:
        infobox_gallery_rel_end_pos = input_str[infobox_gallery_start_pos:].find("{{Gallery/end}}")
        
        infobox_gallery_abs_end = infobox_gallery_start_pos + infobox_gallery_rel_end_pos + len("{{Gallery/end}}")
        infobox_gallery_segment = input_str[infobox_gallery_start_pos:infobox_gallery_abs_end]

        if infobox_gallery_segment.lower().find('youtube') == -1:
            input_str = input_str[:infobox_gallery_start_pos] + input_str[infobox_gallery_abs_end:]
            input_str = input_str.replace('## Gallery', '')
        else:
            # example: Youtube|whJ471G5_Y0-> https://www.youtube.com/watch?v=whJ471G5_Y0
            input_str = input_str.replace('Youtube|', 'https://www.youtube.com/watch?v=')
            input_str = input_str.replace('youtube|', 'https://www.youtube.com/watch?v=')

    # remove  html tags:
    input_str = re.sub(r"<.*?>", "", input_str)

    # remove other language names from below:
    input_str = remove_entity(input_str, entity_start_pattern="\n\nja:")
    
    # remove blocks like book\n| image = Item book s.png\n|#


    # remove {{Pronunciation|
    input_str = remove_entity(input_str, entity_start_pattern="{{Pronunciation|", entity_end_pattern="}} ")
    #input_str = remove_entity(input_str, entity_start_pattern="onunciation|", entity_end_pattern="\n}}\n\n")

    input_str = remove_entity(input_str, entity_start_pattern="#tag:templatestyles", entity_end_pattern="}}\n")

    input_str = input_str.replace('{{clear}}', '')


    input_str = input_str.replace("\'\'\'", "'")
    input_str = input_str.replace("&nbsp", " ")
    input_str = input_str.replace("|| Find its location ", "")

    # change to remove png later!
    input_str = input_str.replace("IconLink|", "")
    input_str = input_str.replace("sprite|", "")
    input_str = input_str.replace("\\qquad", "")
    input_str = input_str.replace('|- style="vertical-align:top;"', "")
    

    # usually have nothing in it, so remove maybe?
    input_str = input_str.replace("{{SpellNav}}", "")   

    # ##References section is broken for some reason, better to delete
    input_str = remove_entity(input_str, entity_start_pattern="## References\n\n")

    return input_str.strip('\n')


if __name__ == "__main__":
    INPUT_DIR = "./pages_to_process"
    OUTPUT_DIR = "./input_data_v2"

    for root, subdirs, files in os.walk(os.path.abspath(INPUT_DIR)):
        if files:
            for filename in files:

                # skip documentation pages
                if filename.lower().startswith('documentation'):
                    continue
                curr_filepath = os.path.join(root, filename)
                
                with open(curr_filepath, 'r', encoding="utf8") as file:
                    content = file.read()
                
                processed_content = process_text(content)

                with open(os.path.join(OUTPUT_DIR, filename), 'w', encoding="utf8") as out_file:
                    out_file.write(processed_content)

