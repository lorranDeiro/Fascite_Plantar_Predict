import random
import pandas as pd
import sqlite3
import os
import numpy as np
from datetime import datetime
import matplotlib.pyplot as plt

def conexao():
    try:
        return sqlite3.connect('pacientes.db')
    except sqlite3.Error as e:
        print(e)
    return None

def tabela(conn):
    try:
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS pacientes (
                            id INTEGER PRIMARY KEY,
                            nome TEXT NOT NULL,
                            dia_nasc INTEGER,
                            mes_nasc INTEGER,
                            ano_nasc INTEGER,
                            genero TEXT,
                            localidade TEXT,
                            id_registo INTEGER,
                            data_registo TEXT,
                            horario_saida TEXT,
                            contacto TEXT,
                            dor_articulacoes INTEGER,
                            arco_pe TEXT,
                            horas_corrida REAL,
                            uso_saltos INTEGER,
                            fascite INTEGER);''')
    except sqlite3.Error as e:
        print(e)

def cid_cart(conn, paciente):
    sql = '''INSERT INTO pacientes(nome,dia_nasc,mes_nasc,ano_nasc,genero,localidade,id_registo,data_registo,horario_saida,contacto,dor_articulacoes,arco_pe,horas_corrida,uso_saltos,fascite)
             VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?);'''
    cur = conn.cursor()
    cur.execute(sql, paciente)
    conn.commit()
    return cur.lastrowid

def ficha(num_pacientes):
    cidades = ["Coimbra", "Aveiro", "Viseu"]
    pacientes = []

    for _ in range(num_pacientes):
        nome = input("Insira o nome do paciente: ")
        genero = "Feminino" if nome.endswith('a') or nome.endswith('e') else "Masculino"
        
        d = random.randint(1, 28)
        m = random.randint(1, 12)
        a = random.randint(2023,2024)
        hi = random.randint(0, 23)
        while True:
            hf = random.randint(0, 23)
            if hf <= hi:
                hf = random.randint(0, 23)
            else:
                break
            

        paciente = (
            nome,
            random.randint(1, 28),
            random.randint(1, 12),
            random.randint(1950, 2004),
            genero,
            random.choice(cidades),
            random.randint(10000, 99999),
            f"{d}/{m}/{a} {hi:02d}:{random.randint(0, 59):02d}",
            f"{d}/{m}/{a} {hf:02d}:{random.randint(0, 59):02d}",
            f"+3519{random.randint(10, 99)}-{random.randint(100, 999)}-{random.randint(100, 999)}",
            random.choice([0, 1]),
            random.choice(["normal", "arco alto", "pe chato"]),
            random.uniform(1, 5),
            random.choice([0, 1]),
            random.choice([0, 1]),
        )
        pacientes.append(paciente)

    conn = conexao()
    if conn:
        tabela(conn)
        for paciente in pacientes:
            cid_cart(conn, paciente)
        conn.close()

    df = pd.DataFrame(pacientes, columns=['nome', 'dia_nasc', 'mes_nasc', 'ano_nasc', 'genero', 'localidade', 'id_registo',
                                          'data_registo', 'horario_saida','contacto', 'dor_articulacoes', 'arco_pe', 'horas_corrida', 'uso_saltos', 'fascite'])
    df.to_csv("pacientes.csv", index=False)

    return df

def carrega_fi():
    if os.path.exists("pacientes.csv"):
        return pd.read_csv("pacientes.csv")
    else:
        print("Ficheiro pacientes.csv nao encontrado.")
        return pd.DataFrame()

def idade_calc(dia_nasc, mes_nasc, ano_nasc, data_registro):
    data_nasc = datetime(ano_nasc, mes_nasc, dia_nasc)
    data_reg = datetime.strptime(data_registro, "%d/%m/%Y %H:%M")
    return data_reg.year - data_nasc.year - ((data_reg.month, data_reg.day) < (data_nasc.month, data_nasc.day))

def triagem(paciente):
    print("Triagem:\n")
    print("Opções de entrada de dados:")
    print("1. Gerar dados automaticamente")
    print("2. Adicionar Paciente")
    print("3. Adicionar dados munalmente")
    opcao = input("Escolha uma opção: ")

    pezinho = ["normal", "arco alto", "pe chato"]
    

    if opcao == "1":
        paciente['peso'] = np.random.randint(50, 100, size=len(paciente))
        paciente['idade'] = paciente.apply(lambda row: idade_calc(row['dia_nasc'], row['mes_nasc'], row['ano_nasc'], row['data_registo']), axis=1)
        paciente['horas_corrida'] = np.random.uniform(1, 5, size=len(paciente))
        #paciente.loc[paciente['genero'] == 'Feminino', 'uso_saltos'] = np.random.choice([0, 1], size=len(paciente[paciente['genero'] == 'Feminino']))
        paciente['uso_saltos'] = np.random.choice([0, 1], size=len(paciente))
        paciente['arco_pe'] = np.random.choice(pezinho, size=len(paciente))
        paciente['dor_articulacoes'] = np.random.choice([0, 1], size=len(paciente))
        

    elif opcao == "2":
        paciente_extra = int(input("Quantos pacientes deseja inserir manualmente? "))
        paciente_novo = ficha(paciente_extra)
        paciente = pd.concat([paciente, paciente_novo], ignore_index=True)

    elif opcao == "3":
        for idx, row in paciente.iterrows():
            nome = row['nome']
            print(f"Paciente: {nome}")
            peso = float(input(f"Insira o peso do paciente {nome}: "))
            horas_corrida = float(input(f"Horas de corrida do paciente {nome}: "))
            uso_saltos = int(input(f"Uso de saltos pelo paciente {nome} (0/1): "))
            fascite = int(input(f"Fascite do paciente {nome} (0/1): "))

            

            paciente.at[idx, 'peso'] = peso
            paciente.at[idx, 'horas_corrida'] = horas_corrida
            paciente.at[idx, 'uso_saltos'] = uso_saltos
            paciente.at[idx, 'fascite'] = fascite

        paciente['idade'] = paciente.apply(lambda row: idade_calc(row['dia_nasc'], row['mes_nasc'], row['ano_nasc'], row['data_registo']), axis=1)


    else:
        print("Opção inválida.")
        return paciente

    return paciente

def consulta(individuo, id_utente=None, localidade=None, start=None, end=None):

    if id_utente is not None:
        pacientes = individuo[individuo['id_registo'] == id_utente]
    elif localidade is not None:
        pacientes = individuo[individuo['localidade'] == localidade]
    else:
        pacientes = individuo

    return pacientes

def medico(pacientes):
    
    peso_s = 58
    peso_d = 70
    corrida_s = 2.25
    corrida_d = 1.32
    salto_s = 0
    salto_d = 1
    dor_s = 0
    dor_d = 1
    pe_s = ["normal", "arco alto"]
    pe_d = "pe chato"

    alter = []
    dados_dia = {}

    for idx, paciente in pacientes.iterrows():
        d_pontos = 0
        s_pontos = 0
        fascite_anterior = paciente['fascite']

        
        if abs(paciente['peso'] - peso_d) < abs(paciente['peso'] - peso_s):
            d_pontos += 1
        else:
            s_pontos += 1

        if abs(paciente['horas_corrida'] - corrida_d) < abs(paciente['horas_corrida'] - corrida_s):
            d_pontos += 1
        else:
            s_pontos += 1

        if paciente['uso_saltos'] == salto_d:
            d_pontos += 1
        else:
            s_pontos += 1

        if paciente['dor_articulacoes'] == dor_d:
            d_pontos += 1
        else:
            s_pontos += 1

        if paciente['arco_pe'] == pe_d:
            d_pontos += 1
        elif paciente['arco_pe'] in pe_s:
            s_pontos += 1

        # Determinar nova condição de fascite
        d_new = 1 if d_pontos >= 3 else 0
        pacientes.at[idx, "fascite"] = d_new

        registro_data = datetime.strptime(paciente['data_registo'], "%d/%m/%Y %H:%M")
        horario_saida = datetime.strptime(paciente['horario_saida'], "%d/%m/%Y %H:%M")
        

        if registro_data.date() not in dados_dia:
            dados_dia[registro_data.date()] = {"com_fascite": 0, "sem_fascite": 0}

        if d_new == 1:
            dados_dia[registro_data.date()]["com_fascite"] += 1
        else:
            dados_dia[registro_data.date()]["sem_fascite"] += 1

        if d_new != fascite_anterior:
            alter.append({
                "ID Utente": paciente['id_registo'],
                "Nome": paciente['nome'],
                "Fascite Anterior": fascite_anterior,
                "Fascite Atual": d_new
            })

    if alter:
        print("Pacientes com alterações após análise médica:")
        for alt in alter:
            print(f"ID Utente: {alt['ID Utente']}, Nome: {alt['Nome']}, Fascite Anterior: {alt['Fascite Anterior']}, Fascite Atual: {alt['Fascite Atual']}")
    else:
        print("Nenhum paciente teve alteração na sua ficha após análise médica.")

    # Produção do relatório estatístico
    print("Relatório Estatístico:")
    for data, diagn in dados_dia.items():
        print(f"Data: {data}")
        print(f"Número de pacientes com fascite plantar: {diagn['com_fascite']}")
        print(f"Número de pacientes sem fascite plantar: {diagn['sem_fascite']}")
        print()

        if alter:
            print("Pacientes com alterações após análise médica:")
            for alt in alter:
                print(f"ID Utente: {alt['ID Utente']}, Nome: {alt['Nome']}, Fascite Anterior: {alt['Fascite Anterior']}, Fascite Atual: {alt['Fascite Atual']}")
        else:
            print("Nenhum paciente teve alteração na sua ficha após análise médica.")
    
    # Gráfico do número de pacientes diagnosticados com ou sem fascite plantar por dia
    datas = list(dados_dia.keys())
    doentes = [diagn['com_fascite'] for diagn in dados_dia.values()]
    saudaveis = [diagn['sem_fascite'] for diagn in dados_dia.values()]

    plt.figure(figsize=(10, 6))
    plt.scatter(doentes, datas, color='b', label='Com Fascite', s=100, alpha=0.6, edgecolors='w', linewidth=2)
    plt.scatter(saudaveis, datas, color='r', label='Sem Fascite', s=100, alpha=0.6, edgecolors='w', linewidth=2)
    plt.ylabel('Data')
    plt.xlabel('Número de Pacientes')
    plt.title('Número de Pacientes Diagnosticados por Dia')
    plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.show()    



def main():
    pacientes = carrega_fi()

    while True:
        print("\nMENU:")
        print("1. Criar Ficheiro CSV")
        print("2. Triagem")
        print("3. Consulta")
        print("4. Medico")
        print("5. Sair")

        opcao = input("Escolha uma opcao: ")
        if opcao == "1":
            num_pacientes = int(input("Quantos pacientes deseja inserir? "))            
            pacientes = ficha(num_pacientes)
            
        elif opcao == "2":
            if not pacientes.empty:
                pacientes = triagem(pacientes)
            else:
                print("Nao ha pacientes para fazer triagem. Crie o ficheiro CSV primeiro.")
        elif opcao == "3":
            if not pacientes.empty:
                id_consulta = input("Insira o ID do Utente para consulta (ou deixe em branco para consulta geral): ").strip()
                cidade_consulta = input("Insira a cidade para consulta (ou deixe em branco para consulta geral): ").strip()

                if id_consulta == "" and cidade_consulta == "":
                    resultado = consulta(pacientes)
                    print(resultado)
                else:
                    try:
                        id_consulta = int(id_consulta) if id_consulta != "" else None

                        resultado = consulta(pacientes, id_utente=id_consulta, localidade=cidade_consulta)
                        if not resultado.empty:
                            print(resultado)
                        else:
                            print("Nenhum resultado encontrado.")
                    except ValueError:
                        print("ID do Utente invalido. Insira um numero valido ou deixe em branco para consulta geral.")
                    else:
                        print("Nao ha pacientes para consulta. Crie o ficheiro CSV primeiro.")
        elif opcao == "4":
            if not pacientes.empty:
                medico(pacientes)
                print("Analise medica concluida.")
            else:
                print("Nao ha pacientes para analise medica. Crie o ficheiro CSV primeiro.")
        elif opcao == "5":
            print("Adeus!")
            break
        else:
            print("Opcao invalida. Escolha novamente.")

if __name__ == "__main__":
    main()
