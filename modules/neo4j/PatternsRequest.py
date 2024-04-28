from neo4j import GraphDatabase


class PatternsRequest:
    driver = None

    def __init__(self):
        uri = "bolt://localhost:7687"  # Modifier l'URI en fonction de votre configuration
        username = "neo4j"
        password = "password"
        self.driver = GraphDatabase.driver(uri, auth=(username, password))

    def location(self, markers):
        output = {}
        for key in markers:
            nodes = self.driver.execute_query(
                '''
                match (c:Constituent)-[:CONSREL*..2]->(w:Word)
                where c.type = "NP"
                and toInteger(split(w.id, '.')[0]) > 1302
                and toLower(w.text) in $array
                with c as constituent
                match (constituent)-[:CONSREL*..]->(w:Word)
                return w.id
                ''',
                array=list(markers[key] | {key})
            )
            output[key] = [record[0] for record in nodes.records]

        return output

    def modality(self, markers):
        output = {}
        for key in markers:
            nodes = self.driver.execute_query(
                '''
                match (c:Constituent)-[:CONSREL]->(w:Word)
                where c.type = "VN"
                and toInteger(split(w.id, '.')[0]) > 1302
                and toLower(w.text) in $array
                with c as constituent
                match (constituent)-[:CONSREL*..]->(w:Word)
                return w.id
                
                UNION
                
                match (c:Constituent)-[:CONSREL]->(w:Word)
                where c.type = "SENT"
                and toInteger(split(w.id, '.')[0]) > 1302
                and toLower(w.text) in $array
                return w.id
                ''',
                array=list(markers[key] | {key})
            )
            output[key] = [record[0] for record in nodes.records]

        return output

    def reason(self, markers):
        output = {}
        for key in markers:
            simpleToken, multiToken = self.splitMultiTokens(list(markers[key] | {key}))

            listMultiToken = self.driver.execute_query(
                '''
                WITH $array AS liste
                unwind liste as words
                MATCH path = (start:Word)-[:NEXT*]->(end:Word)
                where size(words) - 1 = size(relationships(path))
                and all(
                    idx IN range(0, size(words)-2)
                    WHERE (
                        toLower(words[idx]) = toLower((nodes(path)[idx]).text)
                    AND toLower(words[idx+1]) = toLower((nodes(path)[idx + 1]).text))
                )
                and start.text = words[0]
                and end.text = words[size(words) - 1]
                with nodes(path) as result
                unwind result as results
                return collect(results.id) as liste
                ''',
                array=multiToken
            )
            listMultiToken = listMultiToken.records[0][0]

            multiTokenResult1 = set()
            if len(listMultiToken) > 0:
                multiTokenResult1 = self.driver.execute_query(
                    '''                    
                    match (c:Constituent)-[:CONSREL*..]->(w:Word)
                    where w.id in $array
                    and c.type in ["Srel", "Ssub", "PP"]
                    and toInteger(split(w.id, '.')[0]) > 1302
                    with c as constituent
                    match (constituent)-[:CONSREL*..]->(w:Word)
                    return w.id
                    
                    UNION
                    
                    match (c:Constituent{type:"NP"})-[:CONSREL*..]->(c1:Constituent{type:"P+"})-[:CONSREL]->(w:Word)
                    match (c1)<-[:CONSREL]-(:Constituent)-[:CONSREL]->(:Constituent{type: "VPinf"})
                    where w.id in $array
                    and toInteger(split(w.id, '.')[0]) > 1302
                    with c as constituent
                    match (constituent)-[:CONSREL*..]->(w:Word)
                    return w.id
                    
                    UNION
                    
                    match (c:Constituent{type:"NP"})-[:CONSREL]->(c1:Constituent{type:"VPpart"})-[:CONSREL*..]->(w:Word)
                    where w.id in $array
                    and toInteger(split(w.id, '.')[0]) > 1302
                    with c as constituent
                    match (constituent)-[:CONSREL*..]->(w:Word)
                    return w.id
                    ''',
                    array=multiToken
                )
                multiTokenResult1 = set([record[0] for record in multiTokenResult1.records])

            simpleTokenResult1 = set()
            if len(simpleToken) > 0:
                simpleTokenResult1 = self.driver.execute_query(
                    '''            
                    match (c:Constituent)-[:CONSREL*..]->(w:Word)
                    where toLower(w.text) in $array
                    and c.type in ["Srel", "Ssub", "PP"]
                    and toInteger(split(w.id, '.')[0]) > 1302
                    with c as constituent
                    match (constituent)-[:CONSREL*..]->(w:Word)
                    return w.id
                    
                    UNION
                    
                    match (c:Constituent{type:"NP"})-[:CONSREL*..]->(c1:Constituent{type:"P+"})-[:CONSREL]->(w:Word)
                    match (c1)<-[:CONSREL]-(:Constituent)-[:CONSREL]->(:Constituent{type: "VPinf"})
                    where toLower(w.text) in $array
                    and toInteger(split(w.id, '.')[0]) > 1302
                    with c as constituent
                    match (constituent)-[:CONSREL*..]->(w:Word)
                    return w.id
                    
                    UNION
                    
                    match (c:Constituent{type:"NP"})-[:CONSREL]->(c1:Constituent{type:"VPpart"})-[:CONSREL*..]->(w:Word)
                    where toLower(w.text) in $array
                    and toInteger(split(w.id, '.')[0]) > 1302
                    with c as constituent
                    match (constituent)-[:CONSREL*..]->(w:Word)
                    return w.id
                    ''',
                    array=list(simpleToken)
                )
                simpleTokenResult1 = set([record[0] for record in simpleTokenResult1.records])

            output[key] = list(multiTokenResult1 | simpleTokenResult1)

        return output

    def time(self, markers):
        output = {}

        for key in markers:
            simpleToken, multiToken = self.splitMultiTokens(list(markers[key] | {key}))

            multiTokenResult1 = self.driver.execute_query(
                '''
                WITH $array AS liste
                unwind liste as words
                MATCH path = (start:Word)-[:NEXT*]->(end:Word)
                where size(words) - 1 = size(relationships(path))
                and all(
                    idx IN range(0, size(words)-2)
                    WHERE (
                        toLower(words[idx]) = toLower((nodes(path)[idx]).text)
                    AND toLower(words[idx+1]) = toLower((nodes(path)[idx + 1]).text))
                )
                and start.text = words[0]
                and end.text = words[size(words) - 1]
                with nodes(path) as result
                unwind result as results
                with collect(results) as liste
                
                match (c:Constituent)-[:CONSREL]->(w:Word)
                where c.type = "NP"
                and toInteger(split(w.id, '.')[0]) > 1302
                and w in liste
                with c as constituent
                match (constituent)-[:CONSREL*..]->(w:Word)
                return w.id
                ''',
                array=multiToken
            )
            multiTokenResult1 = set([record[0] for record in multiTokenResult1.records])

            simpleTokenResult1 = self.driver.execute_query(
                '''            
                match (c:Constituent)-[:CONSREL]->(w:Word)
                where c.type = "NP"
                and toInteger(split(w.id, '.')[0]) > 1302
                and w.text in $array
                with c as constituent
                match (constituent)-[:CONSREL*..]->(w:Word)
                return w.id
                ''',
                array=list(simpleToken)
            )
            simpleTokenResult1 = set([record[0] for record in simpleTokenResult1.records])

            multiTokenResult2 = self.driver.execute_query(
                '''
                WITH $array AS liste
                unwind liste as words
                MATCH path = (start:Word)-[:NEXT*]->(end:Word)
                where size(words) - 1 = size(relationships(path))
                and all(
                    idx IN range(0, size(words)-2)
                    WHERE (
                        toLower(words[idx]) = toLower((nodes(path)[idx]).text)
                    AND toLower(words[idx+1]) = toLower((nodes(path)[idx + 1]).text))
                )
                and start.text = words[0]
                and end.text = words[size(words) - 1]
                with nodes(path) as result
                unwind result as results
                with collect(results) as liste
                
                match (c1:Constituent {type: "PP"})-[:CONSREL]->(c2:Constituent {type: "P+"})-[:CONSREL]->(w:Word)
                match (c1)<-[:CONSREL]-(:Constituent)-[:CONSREL]->(:Constituent {type: "NP"})
                where w in liste
                and toInteger(split(w.id, '.')[0]) > 1302
                with c1 as c1
                match (c1)-[:CONSREL*..]->(w:Word)
                return w.id
                ''',
                array=multiToken
            )
            multiTokenResult2 = set([record[0] for record in multiTokenResult2.records])

            simpleTokenResult2 = self.driver.execute_query(
                '''            
                match (c1:Constituent {type: "PP"})-[:CONSREL]->(c2:Constituent {type: "P+"})-[:CONSREL]->(w:Word)
                match (c2)<-[:CONSREL]-(:Constituent)-[:CONSREL]->(:Constituent {type: "NP"})
                where w.text in $array 
                and toInteger(split(w.id, '.')[0]) > 1302
                with c1 as c1
                match (c1)-[:CONSREL*..]->(w:Word)
                return w.id
                ''',
                array=list(simpleToken)
            )
            simpleTokenResult2 = set([record[0] for record in simpleTokenResult2.records])

            output[key] = list(multiTokenResult1 | simpleTokenResult1 | multiTokenResult2 | simpleTokenResult2)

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

    def splitMultiTokens(self, liste):
        simpleToken = set()
        multiToken = []

        for token in liste:
            if " " in token:
                multiToken.append(token.split(" "))
            else:
                simpleToken.add(token)

        return (simpleToken, multiToken)
