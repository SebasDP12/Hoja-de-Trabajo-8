class Nodo:
    def ver(self, n=0):
        print(" " * n + self.__class__.__name__)

    def gen(self):
        return "", ""


class Numero(Nodo):
    c = 0

    def __init__(self, valor):
        self.valor = valor
        self.id = Numero.c
        Numero.c += 1

    def ver(self, n=0):
        print(" " * n + f"Float: {self.valor}")

    def gen(self):
        et = f"f{self.id}"
        d = f"{et} dq {self.valor}\n"
        return d, et


class Operacion(Nodo):
    def __init__(self, izq, op, der):
        self.izq = izq
        self.op = op
        self.der = der

    def ver(self, n=0):
        print(" " * n + f"Op({self.op})")
        self.izq.ver(n+2)
        self.der.ver(n+2)

    def gen(self):
        d1, e1 = self.izq.gen()
        d2, e2 = self.der.gen()

        d = d1 + d2

        t = f"""
    fld qword [{e1}]
    fld qword [{e2}]
"""

        if self.op == "+":
            t += "    fadd\n"
        elif self.op == "-":
            t += "    fsub\n"
        elif self.op == "*":
            t += "    fmul\n"
        elif self.op == "/":
            t += "    fdiv\n"

        return d, t


class Salida(Nodo):
    c = 0

    def __init__(self, val, salto=False):
        self.val = val
        self.salto = salto
        self.id = Salida.c
        Salida.c += 1

    def ver(self, n=0):
        print(" " * n + "PrintFloat")

    def gen(self):
        d = ""
        t = ""

        if isinstance(self.val, Numero):
            d_val, et = self.val.gen()
            d += d_val

            fmt = f"fmt{self.id}"
            d += f'{fmt} db "%f",10,0\n'

            t += f"""
    fld qword [{et}]
    sub esp,8
    fstp qword [esp]
    push {fmt}
    call printf
    add esp,12
"""

        elif isinstance(self.val, Operacion):
            d_op, t_op = self.val.gen()
            d += d_op

            tmp = f"tmp{self.id}"
            fmt = f"fmt{self.id}"

            d += f"{tmp} dq 0.0\n"
            d += f'{fmt} db "%f",10,0\n'

            t += t_op
            t += f"""
    fstp qword [{tmp}]
    push dword [{tmp}+4]
    push dword [{tmp}]
    push {fmt}
    call printf
    add esp,12
"""

        return d, t


class Condicional(Nodo):
    def __init__(self, cond, si, no=None):
        self.cond = cond
        self.si = si
        self.no = no

    def ver(self, n=0):
        print(" " * n + f"If({self.cond})")
        for x in self.si:
            x.ver(n+2)
        if self.no:
            print(" " * n + "Else")
            for x in self.no:
                x.ver(n+2)

    def gen(self):
        d = ""
        t = ""
        for x in self.si:
            dx, tx = x.gen()
            d += dx
            t += tx
        if self.no:
            for x in self.no:
                dx, tx = x.gen()
                d += dx
                t += tx
        return d, t


class Ciclo(Nodo):
    def __init__(self, cond, cuerpo):
        self.cond = cond
        self.cuerpo = cuerpo

    def ver(self, n=0):
        print(" " * n + f"While({self.cond})")
        for x in self.cuerpo:
            x.ver(n+2)

    def gen(self):
        d = ""
        t = ""
        for x in self.cuerpo:
            dx, tx = x.gen()
            d += dx
            t += tx
        return d, t


class Iterador(Nodo):
    def __init__(self, v, a, b, cuerpo):
        self.v = v
        self.a = a
        self.b = b
        self.cuerpo = cuerpo

    def ver(self, n=0):
        print(" " * n + f"For {self.v}={self.a}..{self.b}")
        for x in self.cuerpo:
            x.ver(n+2)

    def gen(self):
        d = ""
        t = ""
        for x in self.cuerpo:
            dx, tx = x.gen()
            d += dx
            t += tx
        return d, t


prog = [
    Salida(Numero(5.5)),
    Salida(Operacion(Numero(2.5), "+", Numero(3.5))),
    Condicional(
        "x>5",
        [Salida(Numero(10.2))],
        [Salida(Numero(1.1))]
    )
]


print("AST\n")
for i in prog:
    i.ver()

data = "section .data\n"
text = """
section .text
extern printf
global main

main:
"""

for i in prog:
    d, t = i.gen()
    data += d
    text += t

text += "\n    ret\n"

print("\nASM\n")
print(data)
print(text)