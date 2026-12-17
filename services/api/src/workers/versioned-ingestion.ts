export type BatchProducer<T> = (
  consume: (batch: T[]) => Promise<void>,
) => Promise<void>;

export async function stageBatches<T>(
  produceBatches: BatchProducer<T>,
  sendBatch: (batch: T[]) => Promise<number>,
  maxConcurrency = 2,
): Promise<number> {
  let total = 0;
  const inFlight = new Set<Promise<void>>();
  const allTasks: Promise<void>[] = [];

  const settleOne = async () => {
    if (inFlight.size === 0) return;
    await Promise.race(inFlight);
  };

  await produceBatches(async (batch) => {
    if (batch.length === 0) return;
    const task = (async () => {
      const indexed = await sendBatch(batch);
      if (indexed !== batch.length) {
        throw new Error(`AI service indexed ${indexed} of ${batch.length} chunks`);
      }
      total += indexed;
    })();
    allTasks.push(task);
    inFlight.add(task);
    task.finally(() => inFlight.delete(task)).catch(() => undefined);
    if (inFlight.size >= maxConcurrency) await settleOne();
  });

  await Promise.all(allTasks);

  if (total === 0) {
    throw new Error("No non-empty source chunks were produced");
  }

  return total;
}

export async function stageAndActivate<T>(
  produceBatches: BatchProducer<T>,
  sendBatch: (batch: T[]) => Promise<number>,
  activate: () => Promise<void>,
): Promise<number> {
  const total = await stageBatches(produceBatches, sendBatch);
  await activate();
  return total;
}
