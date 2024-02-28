from mappings import language_map, metric_map, variable_map, message_map, boolean_map, ordering_map
from graphs.prescriptions_old import get_plot
from copy import deepcopy

def choose_option(message, choices, language):
    choices_keys_list = list(choices.keys())
    choices_values_list = list(choices.values())
    while True:
        try:
            full_message = message + "\n" + "\n".join(f"{i + 1} - {choices_values_list[i]}" for i in range(len(choices_values_list))) + "\n"
            choice = int(input(full_message))
            if choice in range(1, len(choices_values_list) + 1):
                return choices_keys_list[choice - 1]
        except:
            pass
        print(message_map[language]["invalid_choice"])
        
def choose_boolean(message, language):
    while True:
        choice = input(message).upper()
        if choice in boolean_map.keys():
            return choice
        print(message_map[language]["invalid_choice"])

def keep_variables(map, elements):
    elements_to_pop = []
    for element in map:
        if element not in elements:
            elements_to_pop.append(element)
    for element in elements_to_pop:
        map.pop(element)

def choose_language():
    return choose_option("Escolha uma língua: / Choose a language:", language_map, "EN")

def choose_metric(language):
    return choose_option(message_map[language]["metric"], metric_map[language], language)
    
def choose_variable(language, metric, variable_map_copy):
    if metric == "user_count":
        keep_variables(variable_map_copy, ["year", "drug_name", "drug_class", "gender"])
    elif metric != "count_presc_details":
        variable_map_copy.pop("presc_details")
    return choose_option(message_map[language]["variable"], {k: v for k, v in variable_map_copy.items() if k != None}, language)

def choose_divide_variable(language, variable, variable_map_copy):
    variable_map_copy.pop(variable)
    return choose_option(message_map[language]["divide_variable"], variable_map_copy, language)

def choose_if_stacked(language):
    return choose_boolean(message_map[language]["stacked"], language)

def choose_ordering(language):
    return choose_option(message_map[language]["ordering"], ordering_map[language], language)

def choose_img_path(language):
    img_path = input(message_map[language]["img_path"])
    return img_path if img_path != "" else None 

if __name__ == "__main__":
    language = choose_language()
    variable_map_copy = deepcopy(variable_map[language])
    metric = choose_metric(language)
    variable = choose_variable(language, metric, variable_map_copy)
    divide_variable = choose_divide_variable(language, variable, variable_map_copy)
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
    