"""Free procedural sound for Rook Survives (v6: water/rain/surf/splash/drip rebuilt from single drops + bubbles) (no samples, no hiss).
Three buses: MUS (music), SFX (actions), BED (ambience: rain, water, rumble).
Mixing rules (sound-design skill + user feedback 2026-11-30 "water too loud"):
  voice = reference; music ~18-20 dB under the voice; SFX >= 6 dB under the voice;
  ambience beds very low. qa_guard() measures every 0.5 s window and turns
  SFX/BED/MUS down automatically where they come too close to the voice."""
import numpy as np, soundfile as sf
SR = 48000
def movavg(x, n):
    """fast moving average (cumsum) - np.convolve with long windows is far too slow on 9-min audio"""
    c = np.cumsum(np.insert(x, 0, 0.0)); y = (c[n:]-c[:-n])/n; p = n//2
    return np.concatenate([np.full(p, y[0]), y, np.full(len(x)-len(y)-p, y[-1])])

class Mix:
    def __init__(self, total):
        self.N = int(total*SR); self.total = total
        self.MUS = np.zeros(self.N); self.SFX = np.zeros(self.N); self.BED = np.zeros(self.N)
        self.rng = np.random.default_rng(7)
    def add(self, bus, start, sig, g=1.0):
        buf = getattr(self, bus); i = int(start*SR)
        if i >= self.N or len(sig) == 0: return
        if i < 0: sig = sig[-i:]; i = 0
        n = min(len(sig), self.N-i); buf[i:i+n] += sig[:n]*g
    # ---------- building blocks ----------
    def tt(self, d): return np.arange(int(d*SR))/SR
    def env(self, d, a=0.005, dec=0.2): t = self.tt(d); return np.minimum(1, t/a)*np.exp(-t/dec)
    def noise(self, n, a=0.05):
        """low-passed noise (one-pole via exp kernel) -> no hiss"""
        L = max(2, int(1/a)); return movavg(self.rng.standard_normal(n), L)*np.sqrt(L)*0.6
    def piano(self, f, d=2.5, v=0.3):
        t = self.tt(d); s = np.sin(2*np.pi*f*t)+0.35*np.sin(4*np.pi*f*t)*np.exp(-t*3)+0.15*np.sin(6*np.pi*f*t)*np.exp(-t*5)
        return s*np.minimum(1, t/0.006)*np.exp(-t/0.9)*v
    def pad(self, freqs, d, v=0.08, att=1.5):
        t = self.tt(d); s = sum(np.sin(2*np.pi*f*t)+0.6*np.sin(2*np.pi*f*1.004*t)+0.3*np.sin(2*np.pi*f*2.002*t) for f in freqs)
        return s*np.minimum(1, t/att)*np.minimum(1, (d-t)/att)*v
    def thump(self, f=55, d=0.5, v=0.5):
        t = self.tt(d); return np.sin(2*np.pi*(f+40*np.exp(-t*25))*t)*np.exp(-t*9)*v
    def drone(self, d, base=55, v=0.07):
        t = self.tt(d); s = np.sin(2*np.pi*base*t)+0.7*np.sin(2*np.pi*base*1.5*1.003*t)+0.4*np.sin(2*np.pi*base*2*t)
        s *= 0.6+0.4*np.sin(2*np.pi*0.08*t)**2; return s*np.minimum(1, t/2)*np.minimum(1, (d-t)/1.0)*v
    def shimmer(self, d, v=0.025):
        t = self.tt(d); s = sum(np.sin(2*np.pi*f*t)*(0.5+0.5*np.sin(2*np.pi*(0.3+k*0.17)*t)) for k, f in enumerate([1318.5, 1567.98, 1975.5]))
        return s*np.minimum(1, t/2)*np.minimum(1, (d-t)/1.5)*v
    # ---------- music ----------
    def progression(self, start, d, chords, beat=2.4, v=0.07, oct_=2, pv=0.16):
        t0 = start; k = 0
        while t0 < start+d-0.5:
            ch = chords[k % len(chords)]; seg = min(beat*2, start+d-t0)
            self.add('MUS', t0, self.pad(ch, seg+1.0, v, att=0.8))
            for j, f in enumerate(ch+[ch[1]*2]):
                if t0+j*beat/2 < start+d: self.add('MUS', t0+j*beat/2, self.piano(f*oct_, 2.5, pv))
            t0 += beat*2; k += 1
    def pulse(self, start, d, bpm=60, v=0.35, double=True):
        t0 = start; step = 60/bpm
        while t0 < start+d:
            self.add('MUS', t0, self.thump(50, 0.5, v))
            if double: self.add('MUS', t0+0.22, self.thump(46, 0.5, v*0.6))
            t0 += step
    def sting(self, t0, v=0.5):
        t = self.tt(2.5); s = sum(np.sin(2*np.pi*f*t) for f in [233.1, 246.9, 466.2, 493.9])*np.exp(-t*1.2)*np.minimum(1, t/0.01)
        self.add('MUS', t0, s, v*0.12); self.add('MUS', t0, self.thump(38, 1.5, v))
    # ---------- sfx ----------
    def step(self, t0, v=0.25):
        n = int(0.2*SR); t = np.arange(n)/SR
        self.add('SFX', t0, (np.sin(2*np.pi*95*t)*0.8+self.noise(n, 0.2)*0.3)*np.minimum(1, t/0.002)*np.exp(-t/0.035), v)
    def steps(self, t0, d, rate=0.36, v=0.22):
        t = t0
        while t < t0+d: self.step(t, v*(0.85+0.3*self.rng.random())); t += rate
    def buzz(self, t0, d, v=0.03):
        t = self.tt(d); s = np.sign(np.sin(2*np.pi*100*t))*0.25+np.sin(2*np.pi*200*t)*0.4
        gate = np.where(np.sin(2*np.pi*7*t+np.sin(2*np.pi*3.1*t)*3) > -0.2, 1, 0.15); self.add('BED', t0, s*gate, v)
    def clunk(self, t0, v=0.4):
        n = int(0.5*SR); t = np.arange(n)/SR; self.add('SFX', t0, (np.sin(2*np.pi*90*t)+self.noise(n, 0.15)*0.4)*np.minimum(1, t/0.001)*np.exp(-t/0.08), v)
    def click(self, t0, v=0.2):
        n = int(0.05*SR); t = np.arange(n)/SR; self.add('SFX', t0, np.sin(2*np.pi*2400*t)*np.exp(-t/0.004)+np.sin(2*np.pi*900*t)*np.exp(-t/0.01), v)
    def rumble(self, t0, d, v=0.06, f=42):
        t = self.tt(d); s = np.sin(2*np.pi*f*t+np.sin(2*np.pi*0.7*t)*2)+0.5*np.sin(2*np.pi*f*1.5*t)+self.noise(len(t), 0.004)*2
        self.add('BED', t0, s*np.minimum(1, t/0.8)*np.minimum(1, (d-t)/0.8), v)
    # ---------- WATER v6 (2026-12-05, user: "rain makes weird noises, water sounds strange") ----------
    # Old versions were smoothed noise with a 2 Hz wobble (sounded like a hissing fan) and a 1900->0 Hz chirp drip (sounded like a laser).
    # Real water = MANY single events: drop impacts (grains of band-passed noise) + bubble "plinks" (Minnaert: damped sine whose
    # pitch RISES while it decays). Same physics as video-studio/shared/rain_synth.py (skill real-rain). Every layer is
    # normalised to RMS 0.6 (= the old noise() level), so existing v values in sound.py keep their loudness.
    def _flt(self, x, lo=None, hi=None, o=2):
        """zero-phase Butterworth-shaped filter in the frequency domain (numpy only, no scipy)"""
        X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); g = np.ones_like(f)
        if hi: g /= np.sqrt(1+(f/hi)**(4*o))
        if lo: g /= np.sqrt(1+(lo/np.maximum(f, 1e-3))**(4*o))
        return np.fft.irfft(X*g, len(x))
    def _conv(self, a, k):
        """same-length FFT convolution (replaces scipy fftconvolve)"""
        L = len(a)+len(k)-1; N = 1 << (L-1).bit_length(); y = np.fft.irfft(np.fft.rfft(a, N)*np.fft.rfft(k, N), N)[:L]
        s_ = (len(k)-1)//2; return y[s_:s_+len(a)]
    def _rms(self, x, r=0.6): return x/(np.sqrt(np.mean(x**2))+1e-12)*r
    def _grains(self, n, rate, lo, hi, L, kinds=6):
        """dense drop impacts: Poisson impulses (lognormal amp) convolved with tiny band-passed noise bursts.
        Several different bursts (kinds) - one fixed burst gives every drop the same colour = audible comb/stripes."""
        rate = np.broadcast_to(rate, (n,))/kinds; m = int(L*SR)+64; out = np.zeros(n)
        for _ in range(kinds):
            hits = self.rng.random(n) < np.clip(rate/SR, 0, 1); tr = np.zeros(n); k = hits.sum()
            tr[hits] = self.rng.lognormal(0, 0.7, k)*self.rng.choice([-1, 1], k)
            Lk = int(m*self.rng.uniform(0.6, 1.4)); kern = self._flt(self.rng.standard_normal(Lk), lo, hi)*np.exp(-np.linspace(0, 7, Lk))
            out += self._conv(tr, kern)
        return out
    def _plink(self, f0, tau, rise):
        m = int(tau*6*SR); t = np.arange(m)/SR; f = f0*(1+rise*t/(tau*6)); ph = 2*np.pi*np.cumsum(f)/SR
        return np.sin(ph)*np.exp(-t/tau)*np.minimum(1, t*SR/20)
    def _plinks(self, n, rate, flo, fhi, tlo, thi, rlo=0.1, rhi=0.2):
        out = np.zeros(n); i = 0
        while True:
            i += int(self.rng.exponential(SR/max(1e-3, rate)))
            if i >= n: break
            s_ = self._plink(self.rng.uniform(flo, fhi), self.rng.uniform(tlo, thi), self.rng.uniform(rlo, rhi))*self.rng.lognormal(0, 0.55)
            e = min(n, i+len(s_)); out[i:e] += s_[:e-i]
        return out
    def _fade(self, x, a=1.5):
        t = np.arange(len(x))/SR; d = len(x)/SR; return x*np.minimum(1, t/a)*np.minimum(1, (d-t)/a)
    def rain(self, t0, d, v=0.02, inten=1.0):
        """outdoor rain: 3 grain sizes of drop impacts (warm, LP 5.5k) + a few puddle plinks; breathes with slow gusts (BED)"""
        n = int(d*SR); t = np.arange(n)/SR; g = 1+0.12*np.sin(2*np.pi*t/23+self.rng.uniform(0, 6))+0.08*np.sin(2*np.pi*t/41)
        w = sum(self._grains(n, g*inten*r_, lo, hi, L)*a for (lo, hi, L, r_, a) in
                [(700, 3500, 0.004, 1400, 1.0), (1500, 6000, 0.002, 1800, 0.7), (300, 1500, 0.006, 600, 0.9)])
        w = self._flt(self._flt(w, 120, None), None, 5500)
        p = self._flt(self._plinks(n, 10*inten, 1200, 3800, 0.004, 0.012), None, 3500)
        self.add('BED', t0, self._fade(self._rms(self._rms(w, 1)+self._rms(p, 1)*0.16)), v)
    def water(self, t0, d, v=0.03):
        """moving / rushing water (flood, stream, water around legs): low dense churn + gurgling low bubbles, no wobble (BED)"""
        n = int(d*SR)
        w = self._grains(n, 900, 200, 1800, 0.008)+0.5*self._grains(n, 1500, 900, 4000, 0.003)
        w = self._flt(w, 80, 4500)
        p = self._flt(self._plinks(n, 18, 300, 1100, 0.008, 0.025, 0.15, 0.35), None, 2500)
        self.add('BED', t0, self._fade(self._rms(self._rms(w, 1)+self._rms(p, 1)*0.35)), v)
    def surf(self, t0, d, v=0.02, period=6.5):
        """sea waves: each wave swells (low roar, filter opens) then breaks into foam fizz that hisses away; irregular timing (BED)"""
        n = int(d*SR); body = self._flt(self.rng.standard_normal(n), 60, 900); foam = self._flt(self._grains(n, 2500, 1500, 7000, 0.002), 300, 6000)
        envb = np.zeros(n); envf = np.zeros(n); tt_ = 0.0
        while tt_ < d:
            per = period*self.rng.uniform(0.75, 1.3); a = self.rng.uniform(0.6, 1.0); i0 = int(tt_*SR); m = int(per*SR); x = np.arange(m)/m
            eb = np.where(x < 0.4, (x/0.4)**2, np.exp(-(x-0.4)*5))*a; ef = np.clip((x-0.30)/0.10, 0, 1)**2*np.exp(-np.maximum(0, x-0.40)*6)*a
            e = min(n, i0+m); envb[i0:e] += eb[:e-i0]; envf[i0:e] += ef[:e-i0]; tt_ += per
        sig = self._rms(body, 1)*(0.25+envb)+self._rms(foam, 1)*0.55*envf
        self.add('BED', t0, self._fade(self._rms(sig), 2), v)
    def splash(self, t0, v=0.1, d=0.9):
        """object into water: short burst of big drops + a cluster of bubble plinks + low thump (SFX)"""
        n = int(d*SR); t = np.arange(n)/SR
        burst = self._grains(n, 6000*np.exp(-t*9), 300, 3000, 0.006)
        bub = self._plinks(n, 30, 400, 1600, 0.01, 0.04, 0.2, 0.4)*np.exp(-t*3)
        self.add('SFX', t0, self._rms(self._rms(burst, 1)+self._rms(bub, 1)*0.4, 0.6)*np.minimum(1, t/0.005), v)
        self.add('SFX', t0, self.thump(70, 0.4, v*0.8))
    def drip(self, t0, v=0.12):
        """single water drop: Minnaert plink 600-1100 Hz, pitch rising (was a laser-like falling chirp)"""
        s_ = self._plink(self.rng.uniform(600, 1100), self.rng.uniform(0.018, 0.035), self.rng.uniform(0.12, 0.25))
        self.add('SFX', t0, s_/np.max(np.abs(s_)), v*0.8)
    def meow(self, t0, v=0.2):
        d = 0.7; t = self.tt(d); f = 520+380*np.sin(np.pi*t/d)**0.7-150*(t/d); ph = 2*np.cumsum(np.pi*f)/SR
        self.add('SFX', t0, (np.sin(ph)+0.5*np.sin(2*ph)+0.25*np.sin(3*ph))*(1+0.15*np.sin(2*np.pi*28*t))*np.sin(np.pi*t/d)**0.6, v)
    def purr(self, t0, d, v=0.05):
        t = self.tt(d); s = np.sin(2*np.pi*55*t)*(0.5+0.5*np.sin(2*np.pi*24*t))**2
        self.add('BED', t0, s*np.minimum(1, t/1)*np.minimum(1, (d-t)/1), v)
    def chirp(self, t0, v=0.04):
        d = 0.12; t = self.tt(d); self.add('BED', t0, np.sin(2*np.pi*(3200+2500*np.sin(np.pi*t/d))*t)*np.sin(np.pi*t/d), v)
    def clang(self, t0, v=0.22):
        t = self.tt(1.2); s = sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f, a, k in [(523, 1, 3), (1371, .6, 5), (2219, .4, 7), (311, .5, 2.5)])
        self.add('SFX', t0, s*np.minimum(1, t/0.001), v)
    def creak(self, t0, v=0.12):
        d = 1.2; t = self.tt(d); f = 260+180*t/d; ph = 2*np.pi*np.cumsum(f)/SR
        self.add('SFX', t0, np.sign(np.sin(ph))*0.3*(0.5+0.5*np.sin(2*np.pi*18*t))*np.sin(np.pi*t/d), v)
    def whoosh(self, t0, v=0.15, d=0.9):
        t = self.tt(d); self.add('SFX', t0, self.noise(len(t), 0.03)*np.sin(np.pi*t/d)**2, v)
    def chime(self, t0, v=0.12):
        for k, f in enumerate([659.3, 523.3]): self.add('SFX', t0+k*0.4, self.piano(f, 1.5, 1), v)
    def heartbeat(self, t0, d, v=0.3):
        t = t0
        while t < t0+d: self.add('SFX', t, self.thump(48, 0.4, v)); self.add('SFX', t+0.25, self.thump(44, 0.4, v*0.7)); t += 0.85
    def rewind(self, t0, v=0.2):
        d = 1.6; t = self.tt(d); f = 1800*np.exp(-t*1.5)+120; ph = 2*np.pi*np.cumsum(f)/SR
        self.add('SFX', t0, np.sin(ph)*0.5*np.sin(np.pi*t/d), v); self.whoosh(t0, 0.2, d)
    def scratch(self, t0, n=5, v=0.07):
        for k in range(n):
            m = int(0.1*SR); self.add('SFX', t0+k*0.36, self.noise(m, 0.25)*np.sin(np.pi*np.arange(m)/m), v)
    # ---------- v3 (ep.2): winter sounds, all quiet beds / soft SFX ----------
    def wind(self, t0, d, v=0.02):
        """low howling wind bed (low-passed noise, slow swells)"""
        t = self.tt(d); s = self.noise(len(t), 0.008)*(0.55+0.45*np.sin(2*np.pi*0.13*t+np.sin(2*np.pi*0.05*t)*2))
        self.add('BED', t0, s*np.minimum(1, t/1.5)*np.minimum(1, (d-t)/1.5), v)
    def whistle(self, t0, v=0.06, d=0.45):
        t = self.tt(d); f = 2600+60*np.sin(2*np.pi*28*t); ph = 2*np.pi*np.cumsum(f)/SR
        self.add('SFX', t0, np.sin(ph)*np.minimum(1, t/0.02)*np.minimum(1, (d-t)/0.05), v)
    def crackle(self, t0, d, v=0.05, rate=6.0):
        """campfire bed: soft low roar + random wood pops (v5, ep.3 v2: fire on screen must be audible)"""
        t = self.tt(d); fade = np.minimum(1, t/1.0)*np.minimum(1, (d-t)/1.0)
        self.add('BED', t0, self.noise(len(t), 0.01)*fade*0.5, v)
        n = int(d*rate)
        for k in range(n):
            tk = t0+self.rng.random()*d; self.click(tk, v*(0.3+self.rng.random()*0.7))
    def boil(self, t0, d, v=0.04):
        """rolling boil: dense small bubbles (drip clicks, high) over a soft hiss"""
        for k in range(int(d*14)): self.drip(t0+self.rng.random()*d, v*(0.3+self.rng.random()*0.5))
    def crack(self, t0, v=0.12):
        for k in range(6): self.click(t0+k*0.05+self.rng.random()*0.03, v*(1-k*0.1))
        self.add('SFX', t0, self.piano(2093, 0.6, 1), v*0.25)
    def shatter(self, t0, v=0.12):
        for k in range(26): self.add('SFX', t0+self.rng.random()*1.2, self.piano(1800+self.rng.random()*2400, 0.4, 1), v*0.25*(1-k/30))
        self.add('SFX', t0, self.thump(40, 1.2, v*2))
    def heli(self, t0, d, v=0.05, f=11):
        t = self.tt(d); s = np.sin(2*np.pi*55*t)*np.maximum(0, np.sin(2*np.pi*f*t))**6+self.noise(len(t), 0.02)*0.3*np.maximum(0, np.sin(2*np.pi*f*t))**4
        self.add('BED', t0, s*np.minimum(1, t/1.5)*np.minimum(1, (d-t)/1.5), v)
    def engine(self, t0, d, v=0.05): self.rumble(t0, d, v, 58)
    def radio(self, t0, d, v=0.03):
        t = self.tt(d); gate = (self.rng.random(len(t)//2400+2) > 0.5).repeat(2400)[:len(t)]
        self.add('BED', t0, self.noise(len(t), 0.3)*(0.3+0.7*gate)*np.minimum(1, t/0.2)*np.minimum(1, (d-t)/0.2), v)
    # ---------- v4 (ep.3, 2026-12-05): sea sounds, all quiet beds / soft SFX ----------
    def gull(self, t0, v=0.03):
        for k in range(3):
            d = 0.28; t = self.tt(d); f = 1500-500*t/d+80*np.sin(2*np.pi*30*t); ph = 2*np.pi*np.cumsum(f)/SR
            self.add('BED', t0+k*0.34, (np.sin(ph)+0.3*np.sin(2*ph))*np.sin(np.pi*t/d), v*(1-k*0.2))
    def horn(self, t0, d=2.2, v=0.12, f=98):
        """ship / boat horn: two detuned low saws, soft attack (SFX)"""
        t = self.tt(d); ph = 2*np.pi*f*t; s = (np.sin(ph)+0.5*np.sin(2*ph)+0.33*np.sin(3*ph)+0.6*np.sin(ph*1.006))
        self.add('SFX', t0, s*np.minimum(1, t/0.15)*np.minimum(1, (d-t)/0.4)*0.4, v)
    def thunder(self, t0, v=0.1):
        d = 3.0; t = self.tt(d); self.add('BED', t0, self.noise(len(t), 0.003)*np.exp(-t*1.2)*np.minimum(1, t/0.05)*3, v); self.add('SFX', t0, self.thump(34, 1.6, v*1.5))
    def cough(self, t0, n=3, v=0.12):
        """engine coughing: irregular low bursts"""
        for k in range(n): self.add('SFX', t0+k*0.45+self.rng.random()*0.15, self.thump(60+self.rng.random()*20, 0.25, v))
    def card(self, t0): self.add('SFX', t0, self.thump(48, 1.2, 0.45)); self.whoosh(t0+1.6, 0.1, 0.8)

def finalize(m, narration_path, out_path, limit_db=-6.0):
    """Duck + QA guard. Returns list of fixed windows (time, scene-free)."""
    nar, sr = sf.read(narration_path); x_ = np.arange(int(len(nar)*SR/sr))/SR
    v = np.zeros(m.N); n48 = np.interp(x_, np.arange(len(nar))/sr, nar); v[:min(m.N, len(n48))] = n48[:m.N]
    env = movavg(np.abs(v), int(0.3*SR)); act = np.clip(env/0.04, 0, 1)
    mus = m.MUS*(1-0.55*act)*0.45; sfx = m.SFX*(1-0.35*act)*0.6; bed = m.BED*(1-0.5*act)*0.6
    W = int(0.5*SR); fixes = []; gains = []; cents = []
    vr = [np.sqrt(np.mean(v[i:i+W]**2)) for i in range(0, m.N, W)]
    vref = np.median([r for r in vr if r > 0.01]) if any(r > 0.01 for r in vr) else 0.1
    for k, i in enumerate(range(0, m.N, W)):
        sl = slice(i, i+W); other = mus[sl]+sfx[sl]+bed[sl]; ro = np.sqrt(np.mean(other**2))+1e-9
        lim = vr[k]*10**(limit_db/20) if vr[k] > 0.01 else vref*10**(-3/20)
        g = min(1.0, lim/ro); gains.append(g); cents.append(i+W/2)
        if g < 0.89: fixes.append((round(i/SR, 1), round(20*np.log10(g), 1)))
    gcur = np.interp(np.arange(m.N), cents, np.array(gains))
    gcur = movavg(gcur, int(0.15*SR)); mus *= gcur; sfx *= gcur; bed *= gcur
    mix = v+mus+sfx+bed; mix *= np.clip((m.total-np.arange(m.N)/SR)/1.0, 0, 1)
    mix = np.tanh(mix*1.05)/np.tanh(1.05); mix = mix/np.max(np.abs(mix))*0.9
    sf.write(out_path, np.stack([mix, mix], 1), SR); return fixes
