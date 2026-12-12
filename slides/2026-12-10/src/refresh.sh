#!/bin/bash
# refresh the structure-search view from the running searches and publish it
cd /home/haonan/zero-gripper-public/slides/2026-12-10/src || exit 1
/home/haonan/finger_eval/.venv/bin/python export_gen.py /mnt/nvme1/haonan/zero_gripper_runs/gen_20261210 ../assets/gen.json flat="flat" cradle="cradle" comb="comb, locks" comb_free="comb, free" || exit 1
/home/haonan/finger_eval/.venv/bin/python export_gen.py /mnt/nvme1/haonan/zero_gripper_runs/gen_20261210 ../assets/gen2.json comb_one="one jaw" pins="split fins" comb_square="flat tops" comb_free_stiff="no lock, stiff" || exit 1
/home/haonan/finger_eval/.venv/bin/python export_methods.py /mnt/nvme1/haonan/zero_gripper_runs/codesign_20261210 ../assets/methods.json random="random" turbo="TuRBO" t2a="Transform2Act" bodygen="BodyGen" cuco="CuCo" llm="LLM operator" || exit 1
C2=/mnt/nvme1/haonan/zero_gripper_runs/codesign2_20261211
[ -d $C2 ] && CODESIGN_SPACE=v2 /home/haonan/finger_eval/.venv/bin/python export_methods.py $C2 ../assets/methods2.json random="random" turbo="TuRBO" t2a="Transform2Act" bodygen="BodyGen" cuco="CuCo" llm="LLM operator"
RC=/mnt/nvme1/haonan/zero_gripper_runs/reconfig_20261211
if [ -d $RC ]; then /home/haonan/finger_eval/.venv/bin/python export_methods.py $RC ../assets/reconfig.json prim_root="held at the root" prim_tip="at the tip" prim_tilted="tilted 20 deg" prim_middle="in the middle" prim_all_tasks="one for all"; [ -s $RC/result.json ] && cp $RC/result.json ../assets/reconfig_result.json; fi
python3 make_deck.py ../index.html || exit 1
cd /home/haonan/zero-gripper-public && git add -A slides/2026-12-10 .gitignore && git commit -qm "Dec 10 slides: refresh structure search" && git push -q
