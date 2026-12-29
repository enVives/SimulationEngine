
class LCG:
    def __init__(self, seed, a=1664525, c=1013904223, m=2**32):
        self.seed = seed % m
        self.state = self.seed
        self.a = a
        self.c = c
        self.m = m

    def random(self):
        self.state = (self.a * self.state + self.c) % self.m
        return self.state / self.m

    def uniform(self, low, high):
        return low + (high - low) * self.random()

    def reset(self):
        self.state = self.seed


class RandomStreams:
    def __init__(self, seed=12345, num_streams=4):
        self.streams = [
            LCG(seed + i * 1000)
            for i in range(num_streams)
        ]

    def random(self, stream=0):
        return self.streams[stream].random()

    def uniform(self, low, high, stream=0):
        return self.streams[stream].uniform(low, high)

    def reset(self):
        for stream in self.streams:
            stream.reset()
