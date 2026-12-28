"""A synthetic 10 ms telemetry link. Run with Python 3 and NumPy."""
import binascii
import numpy as np

N, CP, FS = 64, 8, 500_000
PILOT = np.array([-21, -7, 7, 21])
DATA = np.setdiff1d(np.r_[-26:0, 1:27], PILOT)
assert len(DATA) == 48
H = np.array([[0, 0, 0, 1, 1, 1, 1],
              [0, 1, 1, 0, 0, 1, 1],
              [1, 0, 1, 0, 1, 0, 1]], dtype=np.uint8)
INFO = [2, 4, 5, 6]


def encode(bits):
    c = np.zeros((bits.size // 4, 7), dtype=np.uint8)
    c[:, INFO] = bits.reshape(-1, 4)
    c[:, [3, 1, 0]] = (c @ H.T) % 2
    assert not np.any((c @ H.T) % 2)
    return c.reshape(len(bits), -1)


def decode(bits):
    c = bits.reshape(-1, 7).copy()
    s = ((c @ H.T) % 2) @ np.array([4, 2, 1])
    rows = np.flatnonzero(s)
    c[rows, s[rows] - 1] ^= 1
    return c[:, INFO].reshape(len(bits), -1)


def crc(data):
    return np.array([binascii.crc_hqx(row.tobytes(), 0xffff)
                     for row in data], dtype='>u2').view(np.uint8).reshape(-1, 2)


def frames(payload):
    seq = np.arange(len(payload), dtype='>u2').view(np.uint8).reshape(-1, 2)
    body = np.column_stack((seq, payload))
    return np.unpackbits(np.column_stack((body, crc(body))), axis=1)


def source(rng, n):
    # Independent records and labels. All amplitudes in full-scale units.
    truth = rng.random(n) < .20
    a = rng.uniform(.03, .17, n) + .09 * truth
    t = np.arange(160) / 16000
    phi = rng.uniform(0, 2*np.pi, (n, 2))
    x = .35*np.cos(2*np.pi*1000*t + phi[:, :1])
    x += a[:, None]*np.cos(2*np.pi*2000*t + phi[:, 1:])
    x += rng.normal(0, .04, x.shape)
    q = np.clip(np.rint(2048*x), -2048, 2047).astype(int)
    raw = np.packbits(((q[:, :, None] >> np.arange(11, -1, -1)) & 1)
                      .reshape(n, -1).astype(np.uint8), axis=1)
    y = q/2048.
    spec = 2*np.abs(np.fft.rfft(y, axis=1)[:, [10, 20, 30]])/160
    features = np.column_stack((np.sqrt(np.mean(y*y, axis=1)), spec))
    words = np.clip(np.rint(65535*features), 0, 65535).astype('>u2')
    return truth, raw, np.ascontiguousarray(words).view(np.uint8).reshape(n, 8)


def score(data):
    return data[:, 4:6].copy().view('>u2').ravel()/65535.


def transmit(payload, rng, snr_db, h):
    # Unitary DFT, unit-energy data and pilots, perfect timing and known channel.
    bits = frames(payload)
    coded = encode(bits)
    n, m = coded.shape
    blocks = (m+95)//96
    padded = np.pad(coded, ((0, 0), (0, 96*blocks-m)))
    b = 2.*padded.reshape(-1, 48, 2)-1.
    X = np.zeros((len(b), N), complex)
    X[:, DATA] = (b[:, :, 0]+1j*b[:, :, 1])/np.sqrt(2)
    X[:, PILOT] = 1.
    x = np.fft.ifft(X, axis=1, norm='ortho')
    tx = np.concatenate((x[:, -CP:], x), axis=1).ravel()
    rx = np.convolve(tx, h)[:len(tx)]
    sigma = np.sqrt(10.**(-snr_db/10)/2)
    rx += sigma*(rng.normal(size=len(tx))+1j*rng.normal(size=len(tx)))
    y = rx.reshape(-1, N+CP)[:, CP:]
    Z = np.fft.fft(y, axis=1, norm='ortho')[:, DATA] / np.fft.fft(h, N)[DATA]
    evm = np.sqrt(np.mean(abs(Z-X[:, DATA])**2))
    hard = np.stack((Z.real > 0, Z.imag > 0), axis=-1).reshape(n, -1)
    recovered = decode(hard[:, :m].astype(np.uint8))
    out = np.packbits(recovered, axis=1)
    ok = np.all(crc(out[:, :-2]) == out[:, -2:], axis=1)
    exact = np.all(recovered == bits, axis=1)
    assert np.all(ok[exact])
    seconds = (N+CP)*blocks/FS
    assert seconds < .010
    metrics = dict(symbols=blocks, air_ms=seconds*1000, latency_ms=10+seconds*1000,
                   evm=evm, ber=np.mean(recovered != bits), lost=np.sum(~ok),
                   undetected=np.sum(ok & ~exact), kbps=payload.shape[1]*8*exact.mean()/.010/1000)
    return out[:, 2:-2], ok, metrics


def main():
    train_y, _, train_f = source(np.random.default_rng(31), 2000)
    grid = np.arange(12, 23)/100
    loss = [np.mean((score(train_f) >= t) != train_y) for t in grid]
    old_t, new_t = .15, grid[np.argmin(loss)]
    print(f"Frozen thresholds {old_t:.2f} {new_t:.2f}")
    truth, raw, features = source(np.random.default_rng(32), 1000)
    alarm = (score(features) >= new_t).astype(np.uint8)[:, None]
    h = np.array([1., 0, 0, .35])/np.sqrt(1+.35**2)
    # Verify a noiseless round trip before the noisy trials.
    probe, valid, check = transmit(raw[:4], np.random.default_rng(0), np.inf, h)
    assert valid.all() and np.array_equal(probe, raw[:4]) and check['evm'] < 1e-12
    for i, (name, data) in enumerate(zip(('raw', 'features', 'alarm'), (raw, features, alarm))):
        out, ok, m = transmit(data, np.random.default_rng(40+i), 12, h)
        print(name, ' '.join(f'{k}={v:.6g}' for k, v in m.items()))
        if name == 'features':
            # Both rules request inspection when CRC fails.
            a = ((score(out) >= old_t) | ~ok) != truth
            b = ((score(out) >= new_t) | ~ok) != truth
            joint = np.bincount((2*a + b).astype(int), minlength=4)
            assert joint.sum() == len(truth)
            print('both correct, new errors, corrected, both wrong:', *joint)
            print('new missed inspections:', np.sum(~a & b & truth))


if __name__ == '__main__':
    main()
