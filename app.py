from render_css import *
from render_html import *
from config import *
from render_logic import *

def main():
    apply_css()    
    render_instructions()
    app_use_instructions()
    render_model_logic()  
    footer()    

if __name__=='__main__':
    main()