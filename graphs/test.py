from multiprocessing.pool import Pool
from time import sleep
 
# task executed in a worker process
def task1(letter, number, l):
    # report a message
    print(f'Task executing {letter} {number} {l}', flush=True)
    # block for a moment
    sleep(3)
    # report a message
    print(f'Task done {letter} {number} {l}', flush=True)
 
# protect the entry point
if __name__ == '__main__':
    # create and configure the process pool
    pool = Pool()
    for i in range(3):
        l = [i]
        # issue tasks to the process pool
        x = pool.apply_async(task1, args=("A", i, l))
        y = pool.apply_async(task1, args=("B", i, l))
        z = pool.apply_async(task1, args=("C", i, l))
        x.wait()
        y.wait()
        z.wait()
    # close the process pool
    pool.close()
    # wait for all tasks to finish
    pool.join()