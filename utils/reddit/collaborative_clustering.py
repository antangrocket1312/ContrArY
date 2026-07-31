import pandas as pd
import ast
import sys,os
sys.path.insert(1, os.path.join(sys.path[0], '../'))
from utils.prompting import *
primary_agent = get_prompt("s2_primary_agent")
opposing_agent = get_prompt("s2_opposing_agent")

def search_associated_claim_ground(claims, grp_rebuttal_df):
    search_mask = grp_rebuttal_df['claim_x'].isin(claims)
    remaining_associated_df = grp_rebuttal_df[search_mask]

    dfs = []
    cols = ['subset', 'split', 'id', 'subreddit', 'questionText', 'post_id']
    for side in ["y"]:
        selected_cols = cols + [col for col in remaining_associated_df.columns if f"_{side}" in col]
        temp_df = remaining_associated_df[~remaining_associated_df[f'claim_{side}'].isin(claims)]
        temp_df = temp_df[selected_cols]
        temp_df.columns = [col.replace(f"_{side}", "") for col in temp_df.columns]
        if len(temp_df) > 0:
            dfs += [temp_df.reset_index(drop=True)]

    if len(dfs) > 0:
        remaining_associated_df = pd.concat(dfs)
    else:
        remaining_associated_df = pd.DataFrame(columns=['commentUpVotes'])

    return remaining_associated_df


def search_associated_claim_ground_reverse(claims, grp_rebuttal_df):
    search_mask = grp_rebuttal_df['claim_y'].isin(claims)
    remaining_associated_df = grp_rebuttal_df[search_mask]

    dfs = []
    cols = ['subset', 'split', 'id', 'subreddit', 'questionText', 'post_id']
    for side in ["x"]:
        selected_cols = cols + [col for col in remaining_associated_df.columns if f"_{side}" in col]
        temp_df = remaining_associated_df[~remaining_associated_df[f'claim_{side}'].isin(claims)]
        temp_df = temp_df[selected_cols]
        temp_df.columns = [col.replace(f"_{side}", "") for col in temp_df.columns]
        #         dfs += [temp_df.reset_index(drop=True)]
        #     return dfs
        if len(temp_df) > 0:
            dfs += [temp_df.reset_index(drop=True)]

    if len(dfs) > 0:
        remaining_associated_df = pd.concat(dfs)
    else:
        remaining_associated_df = pd.DataFrame(columns=['commentUpVotes'])

    return remaining_associated_df

def add_id(all_claims):
    for i, claim in enumerate(all_claims):
        claim['id'] = i
    return all_claims