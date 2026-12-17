# Flanker_task.py
#
# Python translation of Demo_FlankerTaak.txt.
# Uses interactive_figure for stimulus presentation and keyboard responses.
#
# Conditions / EEG markers

#   1 = congruent, centre arrow right   (marker 31; response 'l')
#   2 = congruent, centre arrow left    (marker 32; response 'a')
#   3 = incongruent, centre arrow right (marker 33; response 'l')
#   4 = incongruent, centre arrow left  (marker 34; response 'a')

import os
import random
import time

import matplotlib.pyplot as plt
import pandas as pd
from interactive_figure import interactive_figure

import markers

# Set this to True only when the markers module and EEG serial device are ready.
EEG_CONNECTED = True

CONDITION_INFO = {
    1: {"name": "congruent_right", "congruency": "congruent",
        "target": "right", "correct_key": "l", "marker": 31},
    2: {"name": "congruent_left", "congruency": "congruent",
        "target": "left", "correct_key": "a", "marker": 32},
    3: {"name": "incongruent_right", "congruency": "incongruent",
        "target": "right", "correct_key": "l", "marker": 33},
    4: {"name": "incongruent_left", "congruency": "incongruent",
        "target": "left", "correct_key": "a", "marker": 34},
}


def main(debugging = False):
    """Set up and run the Flanker task."""
    global serial_port
    serial_port = None
    
    if debugging:
        participant_number = "999"
        number_of_trials = 10
        instruction_duration = 2
        break_trials = 5
        break_duration = 5
    else:
        participant_number = input("Please provide a participant number: ").strip()
        number_of_trials = 200
        instruction_duration = 10
        break_trials = 25
        break_duration = 5

    # Connect to EEG hardware only if explicitly requested above.
    if EEG_CONNECTED:
        # try to make a connection to the serial cable
        # report error if something unexpected happens
        # return None if no device is found
        try:
            serial_port = markers.connect_serial_port(EEG_CONNECTED)
        except (ImportError, OSError) as error:
            print("Unable to connect to the serial device.")
            print("An exception occurred:", type(error).__name__)
            return

        # quit the experiment when EEG_CONNECTED is True but connection to serial cable fails
        if serial_port is None:
            print("Aborting: markers cannot be sent.")
            return

    # initialize interactive figure
    interactive_figure.create(hide_labels=True, hide_toolbar=True)
    if not debugging:
        interactive_figure.toggle_fullscreen()

    # initialize new data array
    data_all_trials = create_empty_data()

    # run experiment in a try loop in order to catch unexpected errors
    try:
        # tun the whole experiment
        data_all_trials = run_experiment(
            number_of_trials=number_of_trials,
            instruction_duration=instruction_duration,
            break_trials=break_trials,
            break_duration=break_duration,
        )

        # store the data from the experiment
        if debugging:
            save_data(data_all_trials, participant_number, '_DEBUG')
        else:
            save_data(data_all_trials, participant_number)

        # show exit screen
        show_instructions(
            "You are done with the experiment.\n"
            "Thank you for participating.",
            duration=0,
            continue_text="Press any key to close this window.",
        )

        # data_analysis(data_all_trials)

    except Exception:
        # Preserve completed trials when an error occurs.
        if data_all_trials["trial"]:
            save_data(data_all_trials, participant_number, suffix="_ERROR")
        raise

    # in case of an error, close the interactive figure and serial port connection
    finally:
        interactive_figure.close()
        if serial_port is not None:
            try:
                serial_port.close()
            except AttributeError:
                pass


def create_empty_data():
    """Create the dictionary that stores the data of all trials."""
    return {
        "trial": [],
        "condition": [],
        "condition_name": [],
        "congruency": [],
        "target_direction": [],
        "correct_key": [],
        "key": [],
        "correct": [],
        "RT": [],
    }


def run_experiment(number_of_trials=40, instruction_duration=5, break_trials=20, break_duration=5):
    """
    Present instructions, run all trials, and return trial-level data.
    
    Inputs:
    - number_of_trials: and integer indicating the number of trials
    - instruction_duration: the duration in seconds for how long each instruction is shown
    - break_trials: the number of trials after which the participats gets a break
    - break_duraiont: the minimum duration per break in seconds
    """

    # input checks
    if not isinstance(number_of_trials, int):
        raise TypeError('The number of trials should be an integer')
    if not number_of_trials>=0:
        raise ValueError('The number of trials should be a positive integer')

    if not isinstance(instruction_duration, int):
        raise TypeError('The instruction duration should be an integer')
    if not instruction_duration>=0:
        raise ValueError('The instruction duration should be a positive integer')

    if not isinstance(break_trials, int):
        raise TypeError('The break trials should be an integer')
    if not break_trials>=0:
        raise ValueError('The break trials should be a positive integer')
    
    if not isinstance(break_duration, int):
        raise TypeError('The break duration should be an integer')
    if not instruction_duration>=0:
        raise ValueError('The break duration should be a positive integer')
    

    data_all_trials = create_empty_data()

    # show task instructions
    instructions = (
        "You are about to do a Flanker task.\n\n"
        "During this task, nine arrows will appear on screen in a 3 by 3 rectangle.\n"
        "Indicate the direction of the centre arrow.\n"
        "The direction of the other arrows is irrelevant.\n\n"
        "If the centre arrow points LEFT, press 'a'.\n"
        "If the centre arrow points RIGHT, press 'l'."
    )
    show_instructions(instructions, instruction_duration, "Press any key to start the task.")

    # The MATLAB version samples one of the four conditions independently per trial.
    for trial in range(1, number_of_trials + 1):
        # choose random condition per trial
        condition = random.randint(1, 4)

        # run the trial
        response_key, correct, rt = run_trial(condition)

        # store relevant info about the condition of this trial
        info = CONDITION_INFO[condition]

        # append trial data to all_data
        data_all_trials["trial"].append(trial)
        data_all_trials["condition"].append(condition)
        data_all_trials["condition_name"].append(info["name"])
        data_all_trials["congruency"].append(info["congruency"])
        data_all_trials["target_direction"].append(info["target"])
        data_all_trials["correct_key"].append(info["correct_key"])
        data_all_trials["key"].append(response_key)
        data_all_trials["correct"].append(correct)
        data_all_trials["RT"].append(rt)

        # print trial info
        print(
            f"trial: {trial}, condition: {condition}, key: {response_key}, "
            f"correct: {correct}, RT: {rt}"
        )

        # give participant a break
        if trial < number_of_trials and trial % break_trials == 0:
            break_instructions = (
                f"You are at trial {trial} of {number_of_trials}.\n\n"
                "Try to sit as still as possible during the task and blink between trials.\n"
                "Take a short break before you continue."
            )
            show_instructions(
                break_instructions,
                break_duration,
                "Press any key to continue.",
            )

    return data_all_trials


def run_trial(condition):
    """Run one Flanker trial and return response key, correctness, and RT.

    Trial flow:
    1. Fixation cross for a random 0--1 s.
    2. Flanker stimulus for 200 ms while accepting a response.
    3. Fixation cross for a fixed 1 s response interval.

    A response made during the stimulus is retained. In that case the fixed
    fixation interval is simply waited out. If no response occurs during the
    stimulus, the participant can respond during the fixed fixation interval.
    """
    info = CONDITION_INFO[condition]

    # Random pre-stimulus fixation interval
    show_fixation_cross()
    interactive_figure.wait(random.uniform(0, 1)+.5) # random interval of 0.5-1.5 seconds

    # Present the 3 by 3 arrow array for 200 ms and collect an early response.
    show_flanker_stimulus(condition)
    if EEG_CONNECTED:
        markers.send(serial_port,info["marker"])
    start_time = time.perf_counter()
    interactive_figure.wait_for_interaction(0.2)
    response_key = normalise_key(interactive_figure.get_last_key_press())

    # Show a fixed one-second post-stimulus fixation period.
    show_fixation_cross()
    if response_key is not None:
        # A response was already made during stimulus presentation.
        # Keep that response and let the fixation cross remain for 1 second.
        # print(f'RT ={time.perf_counter() - start_time}')
        rt = time.perf_counter() - start_time
        interactive_figure.wait(1.8)
    else:
        # No stimulus-period response: accept a response during the one-second
        # post-stimulus fixation period.
        interactive_figure.wait_for_interaction(1.8)
        rt = time.perf_counter() - start_time
        response_key = normalise_key(interactive_figure.get_last_key_press())

    # RT is always relative to stimulus onset. If no response was made within
    # either response window, save a missing RT.
    if response_key is None:
        rt = None
    else:
        # rt = time.perf_counter() - start_time
        remaining_time = 1.8 - (time.perf_counter() - start_time)
        # print(f'remaining ime = {remaining_time}')
        interactive_figure.wait(max(0.01, remaining_time))

    correct = response_key == info["correct_key"]
    return response_key, correct, rt


def normalise_key(response_key):
    """Return lower-case keys; retain None when no keyboard response occurred."""
    if response_key is None:
        return None
    return response_key.lower()


def show_flanker_stimulus(condition):
    """Draw the appropriate 3 by 3 array of left/right arrows."""
    info = CONDITION_INFO[condition]

    # define the target symbol
    target_arrow = ">" if info["target"] == "right" else "<"

    # define distractor symbol
    if info["congruency"] == "congruent":
        flanker_arrow = target_arrow
    else:
        flanker_arrow = "<" if target_arrow == ">" else ">"

    # reset the figure
    interactive_figure.clear()
    axis = plt.gca()
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1)
    axis.set_aspect("equal")
    axis.axis("off")

    # plot distractors
    x_positions = [0.42, 0.50, 0.58]
    y_positions = [0.58, 0.50, 0.42]

    # loop over x and y coordinates
    for column, x_position in enumerate(x_positions):
        for row, y_position in enumerate(y_positions):
            # plot target in the middle, the flanker at all other positions
            arrow = target_arrow if (row == 1 and column == 1) else flanker_arrow
            plt.text(
                x_position, y_position, arrow,
                fontsize=40,
                fontweight="bold",
                horizontalalignment="center",
                verticalalignment="center",
                color="black",
            )
    interactive_figure.draw()


def show_fixation_cross():
    """Clear the display and show a central fixation cross."""
    interactive_figure.clear()
    axis = plt.gca()
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1)
    axis.set_aspect("equal")
    axis.axis("off")
    plt.text(
        0.5, 0.5, "+", fontsize=64,
        horizontalalignment="center", verticalalignment="center",
    )
    interactive_figure.draw()


def show_instructions(instructions, duration=5, continue_text="Press any key to continue."):
    """
    Show an instruction screen for a specified minimum duration, after which the user can click to continue.
    After the specified duration the functions waits on user input to continue
    
    Inputs:
    - instructions: a string containing the text to be presented
    - duration: the minimal duration of the instruction in seconds (default=5)
    - continue_text: adds text below the instructions once the duration has passed

    Output:
    An interactive figure showing the instructions.
    """

    # count down and update the instructions and countdown every second
    for seconds_left in range(duration, 0, -1):
        interactive_figure.clear()
        draw_central_text(f"{instructions}\n\n{seconds_left}", fontsize=20)
        interactive_figure.wait(1)

    interactive_figure.clear()
    draw_central_text(f"{instructions}\n\n{continue_text}", fontsize=20)
    interactive_figure.wait_for_interaction()


def draw_central_text(text, fontsize):
    """Draw centred text on the current interactive figure."""
    axis = plt.gca()
    axis.set_xlim(0, 1)
    axis.set_ylim(0, 1)
    axis.axis("off")
    plt.text(
        0.5, 0.5, text, fontsize=fontsize,
        horizontalalignment="center", verticalalignment="center",
        wrap=True,
    )
    interactive_figure.draw()


def save_data(data_all_trials, participant_number, suffix=""):
    """Save trial-level data as a CSV file in the data directory."""
    df = pd.DataFrame(data_all_trials)
    filename = os.path.realpath(
        f"Flanker_data/Flanker_S{participant_number}{suffix}.csv"
    )
    df.to_csv(filename, index=False)
    print(f"\nObtained data:\n{df}\n")
    print(f"Saved data in:\n{filename}\n")


def data_analysis(participant_number):
    """Plot congruent and incongruent correct-response RT distributions."""
    df = pd.read_csv(f"data/Flanker_task_S{participant_number}.csv")

    # This reproduces the MATLAB selection: correct trials with RT < 5 s.
    valid = df["correct"] & (df["RT"] < 5)
    congruent_rt = df.loc[valid & (df["congruency"] == "congruent"), "RT"]
    incongruent_rt = df.loc[valid & (df["congruency"] == "incongruent"), "RT"]

    print(f"Congruent: mean = {congruent_rt.mean():.3f} s, SD = {congruent_rt.std():.3f} s")
    print(f"Incongruent: mean = {incongruent_rt.mean():.3f} s, SD = {incongruent_rt.std():.3f} s")

    figure, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].hist(congruent_rt, bins=10, alpha=0.70, label="Congruent")
    axes[0].hist(incongruent_rt, bins=10, alpha=0.70, label="Incongruent")
    axes[0].set_xlabel("Reaction time (s)")
    axes[0].set_ylabel("Count")
    axes[0].legend()

    axes[1].axis("off")
    axes[1].text(
        0.10, 0.70,
        "Mean and standard deviation of reaction times:\n\n"
        f"Congruent: {congruent_rt.mean():.3f} s ({congruent_rt.std():.3f})\n"
        f"Incongruent: {incongruent_rt.mean():.3f} s ({incongruent_rt.std():.3f})",
        fontsize=12,
    )
    figure.tight_layout()
    plt.show()


if __name__ == "__main__":
    # Work from the directory containing this script, as in EEG_N_back_task.py.
    os.chdir(os.path.dirname(os.path.realpath(__file__)))
    if not(os.path.isdir('Flanker_data')):
        os.makedirs("Flanker_data", exist_ok=True)
    print(f"\nCurrent working directory:\n{os.getcwd()}\n")
    main()
