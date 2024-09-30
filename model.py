from ortools.sat.python import cp_model
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.dates as mdates
from matplotlib.dates import DateFormatter, HourLocator
import datetime

# define data structures and parameters
# Machines
machines = {
    'EM1': {
        'type': 'EM',  # Exposure
        'capacity': 1,
        'setup_time': 15,
        'process_time_per_panel': 20,
    },
    'EM2': {
        'type': 'EM',
        'capacity': 1,
        'setup_time': 15,
        'process_time_per_panel': 20,
    },
    'OV1': {
        'type': 'OV',  # Oven
        'capacity': 20,
        'setup_time': 30,
        'process_time_per_batch': 60,
    },
    'PM1': {
        'type': 'PM',  # Plating Machine
        'capacity': 1,
        'setup_time': 30,
        'process_time_per_panel': 45,
    },
    'PM2': {
        'type': 'PM',
        'capacity': 1,
        'setup_time': 30,
        'process_time_per_panel': 45,
    },
    'IS1': {
        'type': 'IS',  # inspection station
        'capacity': 1,
        'setup_time': 20,
        'process_time_per_panel': 20,
    },
}

# Machine IDs by type
machine_ids_by_type = {
    'EM': ['EM1', 'EM2'],
    'OV': ['OV1'],
    'PM': ['PM1', 'PM2'],
    'IS': ['IS1'],
}

# Operators data
operators = {
    'Operator_A': {
        'skills': ['EM', 'OV'],
        'shift': 'Day',
        'breaks': [
            (10*60, 10*60 + 30),
            (12*60, 13*60),         # 12:00 PM - 1:00 PM (Lunch)
            (14*60, 14*60 + 30),
        ],
        'working_hours': (8*60, 16*60),  # 8:00 AM - 4:00 PM
    },
    'Operator_B': {
        'skills': ['PM', 'IS'],
        'shift': 'Day',
        'breaks': [
            (10 * 60, 10 * 60 + 30),
            (12 * 60, 13 * 60),  # 12:00 PM - 1:00 PM (Lunch)
            (14 * 60, 14 * 60 + 30),
        ],
        'working_hours': (8*60, 16*60),
    },
    'Operator_C': {
        'skills': ['EM', 'PM'],
        'shift': 'Night',
        'breaks': [
            (18*60, 18*60 + 30),
            (20*60, 21*60),       # 8:00 PM - 9:00 PM (Lunch)
            (22*60, 22*60 + 30)
        ],
        'working_hours': (16*60, 24*60),  # 4:00 PM - 12:00 AM
    },
    'Operator_D': {
        'skills': ['OV', 'IS'],
        'shift': 'Night',
        'breaks': [
            (18 * 60, 18 * 60 + 30),
            (20 * 60, 21 * 60),  # 8:00 PM - 9:00 PM (Lunch)
            (22 * 60, 22 * 60 + 30)
        ],
        'working_hours': (16*60, 24*60),
    },
}

# Time horizon (e.g., 5 days in minutes)
num_days = 5
horizon = num_days * 24 * 60  # 5 days * 24 hours * 60 minutes

# Generate operator breaks and off-shift periods over the horizon
for op_id, operator in operators.items():
    operator_breaks = []
    working_start = operator['working_hours'][0]
    working_end = operator['working_hours'][1]
    shift_duration = working_end - working_start
    # Original breaks during the shift
    shift_breaks = operator['breaks']
    for day in range(num_days):
        day_offset = day * 24 * 60
        # Add off-shift periods as breaks
        if working_start > 0:
            # Off-shift before working hours
            off_shift_start = day_offset
            off_shift_end = day_offset + working_start
            operator_breaks.append((off_shift_start, off_shift_end))
        if working_end < 24 * 60:
            # Off-shift after working hours
            off_shift_start = day_offset + working_end
            off_shift_end = day_offset + 24 * 60
            operator_breaks.append((off_shift_start, off_shift_end))
        # Add operator breaks during shift
        for brk in shift_breaks:
            break_start = day_offset + brk[0]
            break_end = day_offset + brk[1]
            operator_breaks.append((break_start, break_end))
    # Update operator's breaks
    operator['breaks'] = operator_breaks

# jobs data with strict operation sequencing
jobs = [
    {
        'job_id': 'WO1',
        'priority': 'High',
        'weight': 3,  # priority (High=3, Medium=2, Low=1)
        'panel_qty': 3,
        'operations': [
            {'op_id': 1, 'machine_type': 'EM'},
            {'op_id': 2, 'machine_type': 'PM'},
            {'op_id': 3, 'machine_type': 'OV'},
            {'op_id': 4, 'machine_type': 'EM'},
            {'op_id': 5, 'machine_type': 'IS'},
        ],
    },
    {
        'job_id': 'WO2',
        'priority': 'Medium',
        'weight': 2,
        'panel_qty': 2,
        'operations': [
            {'op_id': 1, 'machine_type': 'PM'},
            {'op_id': 2, 'machine_type': 'OV'},
            {'op_id': 3, 'machine_type': 'PM'},
            {'op_id': 4, 'machine_type': 'IS'},
        ],
    },
    {
        'job_id': 'WO3',
        'priority': 'High',
        'weight': 3,
        'panel_qty': 3,
        'operations': [
            {'op_id': 1, 'machine_type': 'EM'},
            {'op_id': 2, 'machine_type': 'EM'},
            {'op_id': 3, 'machine_type': 'PM'},
            {'op_id': 4, 'machine_type': 'OV'},
            {'op_id': 5, 'machine_type': 'IS'},
        ],
    },
    {
        'job_id': 'WO4',
        'priority': 'Low',
        'weight': 1,
        'panel_qty': 2,
        'operations': [
            {'op_id': 1, 'machine_type': 'OV'},
            {'op_id': 2, 'machine_type': 'EM'},
            {'op_id': 3, 'machine_type': 'PM'},
            {'op_id': 4, 'machine_type': 'EM'},
            {'op_id': 5, 'machine_type': 'IS'},
        ],
    },
    {
        'job_id': 'WO5',
        'priority': 'Medium',
        'weight': 2,
        'panel_qty': 3,
        'operations': [
            {'op_id': 1, 'machine_type': 'PM'},
            {'op_id': 2, 'machine_type': 'EM'},
            {'op_id': 3, 'machine_type': 'PM'},
            {'op_id': 4, 'machine_type': 'OV'},
            {'op_id': 5, 'machine_type': 'IS'},
        ],
    },
    {
        'job_id': 'WO6',
        'priority': 'High',
        'weight': 3,  # priority (High=3, Medium=2, Low=1)
        'panel_qty': 3,
        'operations': [
            {'op_id': 1, 'machine_type': 'EM'},
            {'op_id': 2, 'machine_type': 'PM'},
            {'op_id': 3, 'machine_type': 'OV'},
            {'op_id': 4, 'machine_type': 'EM'},
            {'op_id': 5, 'machine_type': 'IS'},
        ],
    },
    {
        'job_id': 'WO7',
        'priority': 'Medium',
        'weight': 2,
        'panel_qty': 2,
        'operations': [
            {'op_id': 1, 'machine_type': 'PM'},
            {'op_id': 2, 'machine_type': 'OV'},
            {'op_id': 3, 'machine_type': 'PM'},
            {'op_id': 4, 'machine_type': 'IS'},
        ],
    },
    {
        'job_id': 'WO8',
        'priority': 'High',
        'weight': 3,
        'panel_qty': 3,
        'operations': [
            {'op_id': 1, 'machine_type': 'EM'},
            {'op_id': 2, 'machine_type': 'EM'},
            {'op_id': 3, 'machine_type': 'PM'},
            {'op_id': 4, 'machine_type': 'OV'},
            {'op_id': 5, 'machine_type': 'IS'},
        ],
    },
    {
        'job_id': 'WO9',
        'priority': 'Low',
        'weight': 1,
        'panel_qty': 2,
        'operations': [
            {'op_id': 1, 'machine_type': 'OV'},
            {'op_id': 2, 'machine_type': 'EM'},
            {'op_id': 3, 'machine_type': 'PM'},
            {'op_id': 4, 'machine_type': 'EM'},
            {'op_id': 5, 'machine_type': 'IS'},
        ],
    },
    {
        'job_id': 'WO10',
        'priority': 'Medium',
        'weight': 2,
        'panel_qty': 3,
        'operations': [
            {'op_id': 1, 'machine_type': 'PM'},
            {'op_id': 2, 'machine_type': 'EM'},
            {'op_id': 3, 'machine_type': 'PM'},
            {'op_id': 4, 'machine_type': 'OV'},
            {'op_id': 5, 'machine_type': 'IS'},
        ],
    },
]

# Create the optimization model
model = cp_model.CpModel()

# Time horizon (e.g., 5 days in minutes)
horizon = 5 * 24 * 60

# Initialize data structures for tasks
all_tasks = {}
task_id = 0

# Create dictionaries to hold variables
task_starts = {}
task_ends = {}
task_intervals = {}
task_machines = {}
task_operators = {}
task_jobs = {}

# Maximum panels per subtask (adjust as needed)
max_panels_per_subtask = 1

# Define tasks and variables with task splitting
for job in jobs:
    job_id = job['job_id']
    panel_qty = job['panel_qty']
    for op in job['operations']:
        machine_type = op['machine_type']
        sequence = op['op_id']

        # Determine if task needs splitting
        machine_capacity = machines[next(iter(machine_ids_by_type[machine_type]))]['capacity']
        if machine_capacity == 1:
            # Capacity-1 machine, split the task
            num_subtasks = (panel_qty + max_panels_per_subtask - 1) // max_panels_per_subtask
            for subtask_idx in range(num_subtasks):
                panels_in_subtask = min(max_panels_per_subtask, panel_qty - subtask_idx * max_panels_per_subtask)

                # Define processing time for the subtask
                setup_time = machines[next(iter(machine_ids_by_type[machine_type]))]['setup_time']
                process_time_per_panel = machines[next(iter(machine_ids_by_type[machine_type]))]['process_time_per_panel']
                # Apply setup time only to the first subtask
                if subtask_idx == 0:
                    process_time = setup_time + process_time_per_panel * panels_in_subtask
                else:
                    process_time = process_time_per_panel * panels_in_subtask

                # Define start and end time variables
                t_id = task_id
                suffix = f'{t_id}'
                start_var = model.NewIntVar(0, horizon, 'start' + suffix)
                end_var = model.NewIntVar(0, horizon, 'end' + suffix)

                # Create interval variable
                interval_var = model.NewIntervalVar(start_var, process_time, end_var, 'interval' + suffix)

                # Machine assignment variables
                machine_vars = []
                machine_list = machine_ids_by_type[machine_type]
                for m_id in machine_list:
                    m_var = model.NewBoolVar(f'machine_{m_id}_task_{t_id}')
                    machine_vars.append(m_var)

                # Operator assignment variables
                operator_vars = []
                operator_list = []
                for op_id, operator in operators.items():
                    if machine_type in operator['skills']:
                        o_var = model.NewBoolVar(f'operator_{op_id}_task_{t_id}')
                        operator_vars.append(o_var)
                        operator_list.append(op_id)

                # Store variables
                task_starts[t_id] = start_var
                task_ends[t_id] = end_var
                task_intervals[t_id] = interval_var
                task_machines[t_id] = (machine_vars, machine_list)
                task_operators[t_id] = (operator_vars, operator_list)
                task_jobs[t_id] = {
                    'job_id': job_id,
                    'sequence': sequence,
                    'machine_type': machine_type,
                    'weight': job['weight'],
                    'panel_qty': panels_in_subtask,
                }

                # Add to all_tasks
                all_tasks[t_id] = {
                    'start_var': start_var,
                    'end_var': end_var,
                    'interval_var': interval_var,
                    'machine_vars': machine_vars,
                    'machine_list': machine_list,
                    'operator_vars': operator_vars,
                    'operator_list': operator_list,
                    'job_id': job_id,
                    'sequence': sequence,
                    'machine_type': machine_type,
                    'weight': job['weight'],
                    'panel_qty': panels_in_subtask,
                    'process_time': process_time,
                    'subtask_idx': subtask_idx,
                    'num_subtasks': num_subtasks,
                }

                task_id += 1
        else:
            # For machines with capacity > 1 (e.g., OV), treat as before
            t_id = task_id

            # Define processing time
            setup_time = machines['OV1']['setup_time']
            process_time = setup_time + machines['OV1']['process_time_per_batch']

            # Define start and end time variables
            suffix = f'{t_id}'
            start_var = model.NewIntVar(0, horizon, 'start' + suffix)
            end_var = model.NewIntVar(0, horizon, 'end' + suffix)

            # Create interval variable
            interval_var = model.NewIntervalVar(start_var, process_time, end_var, 'interval' + suffix)

            # Machine assignment variables
            machine_vars = []
            machine_list = machine_ids_by_type[machine_type]
            for m_id in machine_list:
                m_var = model.NewBoolVar(f'machine_{m_id}_task_{t_id}')
                machine_vars.append(m_var)

            # Operator assignment variables
            operator_vars = []
            operator_list = []
            for op_id, operator in operators.items():
                if machine_type in operator['skills']:
                    o_var = model.NewBoolVar(f'operator_{op_id}_task_{t_id}')
                    operator_vars.append(o_var)
                    operator_list.append(op_id)

            # Store variables
            task_starts[t_id] = start_var
            task_ends[t_id] = end_var
            task_intervals[t_id] = interval_var
            task_machines[t_id] = (machine_vars, machine_list)
            task_operators[t_id] = (operator_vars, operator_list)
            task_jobs[t_id] = {
                'job_id': job_id,
                'sequence': sequence,
                'machine_type': machine_type,
                'weight': job['weight'],
                'panel_qty': panel_qty,
            }

            # Add to all_tasks
            all_tasks[t_id] = {
                'start_var': start_var,
                'end_var': end_var,
                'interval_var': interval_var,
                'machine_vars': machine_vars,
                'machine_list': machine_list,
                'operator_vars': operator_vars,
                'operator_list': operator_list,
                'job_id': job_id,
                'sequence': sequence,
                'machine_type': machine_type,
                'weight': job['weight'],
                'panel_qty': panel_qty,
                'process_time': process_time,
                'subtask_idx': None,
                'num_subtasks': 1,
            }

            task_id += 1

# Constraints

# 1. Each task must be assigned to exactly one machine
for t_id, task in all_tasks.items():
    machine_vars = task['machine_vars']
    model.Add(sum(machine_vars) == 1)

# 2. Each task must be assigned to exactly one operator
for t_id, task in all_tasks.items():
    operator_vars = task['operator_vars']
    model.Add(sum(operator_vars) == 1)

# 3. Precedence constraints for tasks within the same job
#    Including synchronization constraints between subtasks and operations
for job in jobs:
    job_id = job['job_id']
    # Get tasks for this job
    job_tasks = [t for t in all_tasks.values() if t['job_id'] == job_id]
    # Group tasks by operation sequence
    operations = {}
    for t in job_tasks:
        operations.setdefault(t['sequence'], []).append(t)

    sequences = sorted(operations.keys())
    for idx in range(len(sequences)):
        current_sequence = sequences[idx]
        current_tasks = operations[current_sequence]

        # If there is a next sequence, set synchronization constraints
        if idx < len(sequences) - 1:
            next_sequence = sequences[idx + 1]
            next_tasks = operations[next_sequence]

            # Synchronization constraint: All subtasks of the current operation must finish before the next operation starts
            max_end_var = model.NewIntVar(0, horizon, f'max_end_job_{job_id}_seq_{current_sequence}')
            model.AddMaxEquality(max_end_var, [t['end_var'] for t in current_tasks])

            for next_task in next_tasks:
                model.Add(next_task['start_var'] >= max_end_var)

        # Optional: If subtasks must be processed in order, add precedence constraints between them
        # For now, we allow subtasks to be processed in any order within the same operation

# 4. Machine capacity constraints
for m_id in machines:
    machine = machines[m_id]
    machine_type = machine['type']
    capacity = machine['capacity']
    intervals = []
    for t_id, task in all_tasks.items():
        if machine_type == task['machine_type']:
            m_vars, m_list = task['machine_vars'], task['machine_list']
            if m_id in m_list:
                idx = m_list.index(m_id)
                m_var = m_vars[idx]
                # Create an optional interval variable based on machine assignment
                interval_name = f"machine_{m_id}_task_{t_id}"
                start_var = task['start_var']
                end_var = task['end_var']
                duration = task['process_time']
                optional_interval = model.NewOptionalIntervalVar(start_var, duration, end_var, m_var, interval_name)
                intervals.append(optional_interval)
    if capacity == 1:
        # No overlap constraint for single capacity machines
        model.AddNoOverlap(intervals)
    else:
        # For machines with capacity > 1, handle batching logic if needed
        # Since the capacity is greater than 1, we need to ensure that the number of concurrent tasks does not exceed capacity
        # This requires cumulative scheduling
        demands = [1] * len(intervals)  # Each task requires 1 unit of capacity
        machine_capacity = capacity
        model.AddCumulative(intervals, demands, machine_capacity)

# 5. Operator capacity constraints with breaks as forbidden intervals
for op_id in operators:
    intervals = []
    operator = operators[op_id]
    # Add operator's breaks as fixed intervals
    for brk in operator['breaks']:
        break_start = brk[0]
        break_duration = brk[1] - brk[0]
        break_interval = model.NewIntervalVar(break_start, break_duration, brk[1], f"{op_id}_break_{break_start}")
        intervals.append(break_interval)
    for t_id, task in all_tasks.items():
        operator_vars, operator_list = task['operator_vars'], task['operator_list']
        if op_id in operator_list:
            idx = operator_list.index(op_id)
            op_var = operator_vars[idx]
            # Create an optional interval variable based on operator assignment
            interval_name = f"operator_{op_id}_task_{t_id}"
            start_var = task['start_var']
            duration = task['process_time']
            end_var = task['end_var']
            optional_interval = model.NewOptionalIntervalVar(start_var, duration, end_var, op_var, interval_name)
            intervals.append(optional_interval)
    # No overlap constraint
    model.AddNoOverlap(intervals)

# Objective function: Minimize total weighted completion time
total_weighted_completion_time = model.NewIntVar(0, horizon * sum(task['weight'] for task in all_tasks.values()), 'total_weighted_completion_time')

weighted_completion_times = []
for t_id, task in all_tasks.items():
    end_var = task['end_var']
    weight = task['weight']
    wct = model.NewIntVar(0, horizon * weight, f'wct_{t_id}')
    model.AddMultiplicationEquality(wct, [end_var, weight])
    weighted_completion_times.append(wct)

model.Add(total_weighted_completion_time == sum(weighted_completion_times))
model.Minimize(total_weighted_completion_time)

# Create a solver and solve the model
solver = cp_model.CpSolver()
solver.parameters.max_time_in_seconds = 300  # Optional: set time limit

status = solver.Solve(model)

if status == cp_model.OPTIMAL or status == cp_model.FEASIBLE:
    print(f'Solution found with objective value {solver.ObjectiveValue()}\n')
    # Extract and display the schedule
    tasks = []
    for t_id, task in all_tasks.items():
        start = solver.Value(task['start_var'])
        end = solver.Value(task['end_var'])
        duration = end - start
        assigned_machine = None
        m_vars, m_list = task['machine_vars'], task['machine_list']
        for idx, m_var in enumerate(m_vars):
            if solver.Value(m_var):
                assigned_machine = m_list[idx]
                break
        assigned_operator = None
        op_vars, op_list = task['operator_vars'], task['operator_list']
        for idx, op_var in enumerate(op_vars):
            if solver.Value(op_var):
                assigned_operator = op_list[idx]
                break
        job_id = task['job_id']
        machine_type = task['machine_type']
        sequence = task['sequence']
        # Store task info for plotting
        tasks.append({
            'Task ID': t_id,
            'Job ID': job_id,
            'Operation': sequence,
            'Machine Type': machine_type,
            'Assigned Machine': assigned_machine,
            'Assigned Operator': assigned_operator,
            'Start': start,
            'Duration': duration,
            'End': end,
        })
        # Optionally print task details
        print(f"Task {t_id} (Job {job_id}, Operation {sequence}, Machine Type {machine_type}):")
        print(f"  Start at {start} min, End at {end} min")
        print(f"  Assigned Machine: {assigned_machine}")
        print(f"  Assigned Operator: {assigned_operator}\n")

    # Generate the Gantt chart
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    import matplotlib.colors as mcolors
    import matplotlib.dates as mdates
    from matplotlib.dates import DateFormatter, HourLocator
    import datetime
    from collections import defaultdict

    # Convert times from minutes to datetime objects
    start_datetime = datetime.datetime(2024, 9, 30, 0, 0, 0)  # Assuming schedule starts on Monday at 8 AM
    for task in tasks:
        task_start_minutes = task['Start']
        task_duration_minutes = task['Duration']
        task['StartTime'] = start_datetime + datetime.timedelta(minutes=task_start_minutes)
        task['EndTime'] = task['StartTime'] + datetime.timedelta(minutes=task_duration_minutes)

    # Group tasks by (Job ID, Operation)
    grouped_tasks = defaultdict(list)
    for task in tasks:
        key = (task['Job ID'], task['Operation'])
        grouped_tasks[key].append(task)

    # Now, create a new list of tasks where each entry represents the entire operation
    grouped_task_list = []

    for key, task_group in grouped_tasks.items():
        job_id, operation = key
        start_times = [t['StartTime'] for t in task_group]
        end_times = [t['EndTime'] for t in task_group]
        assigned_operators = set(t['Assigned Operator'] for t in task_group)
        assigned_machines = set(t['Assigned Machine'] for t in task_group)
        machine_type = task_group[0]['Machine Type']  # Assuming same machine type in group
        # For the label, we can concatenate the operators and machines
        assigned_operator = ','.join(sorted(filter(None, assigned_operators)))
        assigned_machine = ','.join(sorted(filter(None, assigned_machines)))
        grouped_task_list.append({
            'Job ID': job_id,
            'Operation': operation,
            'Machine Type': machine_type,
            'Assigned Machine': assigned_machine,
            'Assigned Operator': assigned_operator,
            'StartTime': min(start_times),
            'EndTime': max(end_times),
            'Duration': (max(end_times) - min(start_times)).total_seconds() / 60,  # Duration in minutes
        })

    # Create a color map for different jobs
    job_colors = {}
    unique_jobs = sorted(set(task['Job ID'] for task in grouped_task_list))
    colors = list(mcolors.TABLEAU_COLORS.values())
    for idx, job_id in enumerate(unique_jobs):
        job_colors[job_id] = colors[idx % len(colors)]

    # Create the plot
    fig, gnt = plt.subplots(figsize=(15, 8))

    # Set labels
    gnt.set_xlabel('Time')
    gnt.set_ylabel('Jobs')

    # Set grid
    gnt.grid(True)

    # Set y-ticks for jobs
    job_ids = sorted(set(task['Job ID'] for task in grouped_task_list))
    y_ticks = [10 * (i + 1) for i in range(len(job_ids))]
    gnt.set_yticks(y_ticks)
    gnt.set_yticklabels(job_ids)

    # Set x-axis limits
    end_datetime = start_datetime + datetime.timedelta(hours=horizon/60)
    gnt.set_xlim(start_datetime, end_datetime)

    # Major ticks every day
    gnt.xaxis.set_major_locator(mdates.DayLocator())
    gnt.xaxis.set_major_formatter(mdates.DateFormatter('%a'))  # 'Mon', 'Tue', etc.

    # Minor ticks every hour
    gnt.xaxis.set_minor_locator(mdates.HourLocator(byhour=range(0, 23)))  # 8 AM to 4 PM
    gnt.xaxis.set_minor_formatter(mdates.DateFormatter('%H:%M'))

    # Rotate minor tick labels
    plt.setp(gnt.xaxis.get_minorticklabels(), rotation=90)

    # Plot the grouped tasks for each job
    for task in grouped_task_list:
        job_idx = job_ids.index(task['Job ID'])
        y = y_ticks[job_idx] - 5  # Adjust y position
        duration_minutes = task['Duration']
        duration_days = duration_minutes / 1440  # Duration in days
        gnt.broken_barh(
            [(mdates.date2num(task['StartTime']), duration_days)],  # Duration in days
            (y, 9),  # (y position, bar height)
            facecolors=(job_colors[task['Job ID']]),
            edgecolors=('black'),
        )
        # Add text to the bar
        gnt.text(
            mdates.date2num(task['StartTime'] + (task['EndTime'] - task['StartTime']) / 2),
            y + 4.5,  # Center vertically
            f"Op{task['Operation']}-{task['Machine Type']}-{task['Assigned Operator']}",
            ha='center',
            va='center',
            color='black',
            fontsize=6,
        )

    # Format x-axis
    gnt.xaxis.set_major_formatter(mdates.DateFormatter('%a'))
    gnt.xaxis.set_minor_formatter(mdates.DateFormatter('%H:%M'))

    # Adjust layout
    plt.tight_layout()

    # Show the plot
    plt.show()
else:
    print('No feasible solution found :(')