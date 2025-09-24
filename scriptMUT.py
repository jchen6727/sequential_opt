from netpyne import sim, specs

cfg = specs.SimConfig()

cfg.x0 = 0.0
cfg.x1 = 0.0

cfg.update()

result = -10 * cfg.x0 + -12 * cfg.x1

sim.send({'fx': result})