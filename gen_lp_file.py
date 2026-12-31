from taxi_lp import generate_lp
from meta_lp import generate_meta_lp

if __name__=='__main__':
    st = generate_lp(values=True)
    st2 = generate_meta_lp()
    with open("meta.lp", "w") as text_file:
        text_file.write(st)

