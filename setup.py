from setuptools import find_packages, setup

def get_requirments()->list[str]:
    """
    This file will return list of requirements
    """

    requirments_list: list[str]= []
    try:
        with open('requirments.txt', 'r') as file:
            #read lines from files
            lines = file.readlines()
            # process each lines
            for line in lines:
                requirments = line.strip()
                #Igmore empty lines and -e
                if requirments and requirments != '-e .':
                    requirments_list.append(requirments)
    except FileNotFoundError:
        print('requirments.txt file not found')

    return requirments_list

setup(
    name= "NetworkSecurity",
    version = "0.0.1",
    author = "Samiya Memon",
    author_email = "samiyamemon406@gmail.com",
    packages = find_packages(),
    install_requires = get_requirments()
    )