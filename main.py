#print("Olá hoje iremos fazer um algoritmo utilizando a linguagem python")
#print("\n")
#print("O programa terá 2 entradas e uma saída,\ne constitui da média artmetica desses 2 numeros de entrada")
#print("\n")

#a = int(input("Digite um valor inteiro para a: \n"))
#b = int(input("Digite um valor inteiro para b: \n"))

#x = (a + b) / 2

#print(f"O valor de x é: {x}")

var1 = 10
str1 = "Hello " + str(var1) + " World"

def teste():
    strT= str1
    varT= var1
    return "Hello World" + str(varT)
    #return strT

class Banana:
    def __init__(self, cor, sabor):
        self.cor=cor 
        self.sabor=sabor  

    def Comer(self):
        return f"Comendo uma banana {self.cor} que tem gosto {self.sabor}"

#teste = teste()
#print(teste)

banana_nanica = Banana("Amarela", "Doce")
banana_prata = Banana("Verde", "Azedo e doce")

print(banana_nanica.Comer())
print(banana_prata.Comer())