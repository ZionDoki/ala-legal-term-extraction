from neo4j import GraphDatabase


class PatternsRequest:
    driver = None

    def __init__(self):
        uri = "bolt://localhost:7687"  # Modifier l'URI en fonction de votre configuration
        username = "neo4j"
        password = "password"
        self.driver = GraphDatabase.driver(uri, auth=(username, password))

    def basicRequest(self, markers):
        output = {}
        for key in markers:
            nodes = self.driver.execute_query(
                '''
                match (c:Constituent)-[:CONSREL*..2]->(w:Word)
                where c.type = "NP"
                and toInteger(split(w.id, '.')[0]) > 1302
                and w.text in $array
                with c as constituent
                match (constituent)-[:CONSREL*..]->(w:Word)
                return w.id
                ''',
                array=list(markers[key])
            )
            output[key] = [record[0] for record in nodes.records]

        return output

    def getGoldStandard(self, type="location"):
        nodes = self.driver.execute_query(
            '''
            match (c:Concept)--(w:Word)
            where toInteger(split(w.id, '.')[0]) > 1302
            and c.type = $type
            return w.id
            ''',
            type=type
        )

        return [record[0] for record in nodes.records]
