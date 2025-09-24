from netpyne import sim, specs
from netpyne.batchtools.comm import Comm
cfg = specs.SimConfig()

cfg.x0 = 0.0
cfg.x1 = 0.0
# math placeholders
cfg.update()

result = 10 * cfg.x0 + 12 * cfg.x1 # ask about the objective ---

#print(sim._batch_specs)
#comm = Comm()
#print(result)
print(cfg.simLabel)
sim.send({'fx': result})

# calculate fitness function here?


#sim.saveData()

