from sci_anim_kit.motion import cl, ease, out_back, out_cubic, smoother, win


def test_endpoints_and_clamp():
    for f in (ease, smoother, out_cubic, out_back):
        assert abs(f(0)) < 1e-9 and abs(f(1) - 1) < 1e-9
        assert abs(f(-5)) < 1e-9 and abs(f(9) - 1) < 1e-9
    assert cl(2.5) == 1.0 and cl(-1) == 0.0


def test_monotonic():
    xs = [i / 50 for i in range(51)]
    for f in (ease, smoother, out_cubic):
        ys = [f(x) for x in xs]
        assert all(b >= a for a, b in zip(ys, ys[1:]))


def test_out_back_overshoots():
    assert max(out_back(i / 100) for i in range(101)) > 1.0


def test_win_fades_in_and_out():
    assert win(0.0, 1, 3) == 0 and win(2.0, 1, 3) == 1 and win(3.0, 1, 3) == 0
    assert win(99, 1, 3, fo=0) == 1          # fo=0: stays visible
