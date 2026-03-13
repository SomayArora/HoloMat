class Obj:
    def __init__(self):
        self.vertices = []
        self.faces = []

    def load(self, filename):
        self.vertices = []
        self.faces = []
        with open(filename, 'r') as file:
            for line in file:
                if line.startswith('v '):
                    parts = line.strip().split()[1:]
                    self.vertices.append([float(p) for p in parts])
                elif line.startswith('f'):
                    parts = line.strip().split()[1:]
                    face = []
                    for part in parts:
                        idx = part.split('/')[0]
                        face.append(int(idx) - 1)
                    self.faces.append(face)
        return self
