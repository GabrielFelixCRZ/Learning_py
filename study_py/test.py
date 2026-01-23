import os


print("Hello World")

class usuario:
    def __init__(self):
        self.usuarios = []     

    def cadastrar(self, nome, email, idade):
        self.nome = nome
        self.email = email
        self.idade = idade
        self.usuarios.append({"nome": nome, "email": email, "idade": idade})
        print(f"Usuário {nome} cadastrado com sucesso!")
    def listarEspecifico(self, valor):
        chave = "nome" if "@" not in valor else "email" 
        for u in self.usuarios:
            if u[chave] == valor:
                print(f"Nome: {u['nome']}, Email: {u['email']}, Idade: {u['idade']}")
                return
        else:
            print("Usuário não encontrado.")
    def listar(self):
        for u in self.usuarios:
            print(f"Nome: {u['nome']}, Email: {u['email']}, Idade: {u['idade']}")


usuarios = usuario()

def Menu():
    while True:
        
        print("Menu")
        print("Opção 1: Cadastrar Usuário\n")
        print("Opção 2: Listar Usuários\n")
        print("Opção 3: Atualizar Usuário\n")
        print("Opção 4: Deletar Usuário\n")
        print("Opção 5: Sair\n")
        option = input("Escolha uma opção: ")
        match option:
            case '1':
                print("Cadastrar Usuário")
                nome = input("Nome: ")
                email = input("Email: ")
                idade = int(input("Idade: "))
                
                usuarios.cadastrar(nome, email, idade)
                #print(usuario.cadastrar(nome, email, idade))
            case '2':
                os.system('cls' if os.name == 'nt' else 'clear')            
                print("Listar Usuários")
                print("Listar todos os usuários cadastrados?")
                if input("Digite 's' para sim ou 'n' para não: ").lower() == 's':
                    print("Listando todos os usuários...")
                    usuarios.listar()
                    getchar: str = input("Pressione Enter para continuar...")                    
                else:
                    usuarios.listarEspecifico(input("Digite o nome ou o email do usuário que deseja listar: "))
                    print("Listando usuário específico...")
            case '3':
                print("Atualizar Usuário")
            case '4':
                print("Deletar Usuário")
            case '5':
                print("Sair")
                os.system('cls' if os.name == 'nt' else 'clear')
                break
            case _:
                os.system('cls' if os.name == 'nt' else 'clear')
                print("Opção inválida")
        

Menu()