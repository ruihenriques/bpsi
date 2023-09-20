from mappings import language_map, metric_map, variable_map, message_map, boolean_map, ordering_map
from prescriptions import get_plot

def choose_option(message, choices):
    choices_keys_list = list(choices.keys())
    choices_values_list = list(choices.values())
    while True:
        full_message = message + "\n" + "\n".join(f"{i + 1} - {choices_values_list[i]}" for i in range(len(choices_values_list))) + "\n"
        choice = int(input(full_message))
        if choice in range(1, len(choices_values_list) + 1):
            return choices_keys_list[choice - 1]
        print(message_map[language]["invalid_choice"])
        
def choose_boolean(message, language):
    while True:
        choice = input(message)
        if choice in boolean_map.keys():
            return choice
        print(message_map[language]["invalid_choice"])

def keep_variables(map, elements):
    for element in map:
        if element not in elements:
            map.pop(element)

def choose_language():
    return choose_option("Escolha uma língua: / Choose a language:", language_map)

def choose_metric(language):
    return choose_option(message_map[language]["metric"], metric_map[language])
    
def choose_variable(language, metric):
    if metric == "user_count":
        keep_variables(variable_map[language], ["year", "drug_name", "drug_type", "gender"])
    elif metric != "count_presc_details":
        variable_map[language].pop("presc_details")
    return choose_option(message_map[language]["variable"], {k: v for k, v in variable_map[language].items() if k != None})

def choose_divide_variable(language, variable):
    variable_map[language].pop(variable)
    return choose_option(message_map[language]["divide_variable"], variable_map[language])

def choose_if_stacked(language):
    return choose_boolean(message_map[language]["stacked"], language)

def choose_ordering(language):
    return choose_option(message_map[language]["ordering"], ordering_map[language])

def choose_img_path(language):
    img_path = input(message_map[language]["img_path"])
    return img_path if img_path != "" else None 

if __name__ == "__main__":
    language = choose_language()
    metric = choose_metric(language)
    variable = choose_variable(language, metric)
    divide_variable = choose_divide_variable(language, variable)
    if divide_variable is not None:
        stacked = choose_if_stacked(language)
    else:
        stacked = False
    ascending = choose_ordering(language)
    img_path = choose_img_path(language)
    # TODO: Get other parameters
    get_plot(variable, metric, stacked=stacked,
             language=language, divide_by=divide_variable,
             img_path=img_path)
    