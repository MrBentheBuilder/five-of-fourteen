//! Nine-wire decision procedure. Compile with rustc -O frontier.rs.
//! Every directed comparator is explored, including identities and pure swaps.
//! No cache across depths. Only affine rank and exact equality after permutation.
use std::collections::HashSet;
type Family = Vec<u16>;

// Gaussian elimination on F_2^9. Each comparator can change every input by
// a multiple of the same vector e_i+e_j. Thus old rank <= new rank + 1.
fn rank(f: &Family) -> usize {
    let mut pivots = [0u16;9];
    let mut r = 0;
    for &m in f {
        let mut x = m ^ f[0];
        while x!=0 {
            let j = x.trailing_zeros() as usize;
            if pivots[j]==0 {
                pivots[j]=x;
                r+=1;
                break;
            }
            x ^= pivots[j];
        }
    }
    r
}

// A fixed relabeling, no isomorphism assumptions needed. Degree and the
// sums of the degrees of incident hyperedges are heuristics for tie breaks.
fn relabel(f: &mut Family) {
    let mut degree=[0u32;9];
    let mut score=[0u32;9];
    for &m in f.iter() {
        for j in 0..9 {degree[j]+=((m>>j)&1) as u32;}
    }
    for &m in f.iter() {
        let mut s=0;
        for j in 0..9 {if m & (1<<j) != 0 {s+=degree[j];}}
        for j in 0..9 {if m & (1<<j) != 0 {score[j]+=s*s;}}
    }
    let mut order=[0usize,1,2,3,4,5,6,7,8];
    order.sort_unstable_by_key(|&j|(degree[j],score[j],j));
    for m in f.iter_mut(){
        let mut v=0;
        for j in 0..9 {v |= ((*m >> order[j]) & 1)<<j;}
        *m=v;
    }
    f.sort_unstable();
}

fn after(f: &Family, low: u16, high: u16)-> Family {
    let mut g:Family=f.iter().map(|&m|{
        let mut v=m & !(low|high);
        if m & low !=0 && m & high !=0 {v|=low;}
        if m & (low|high) !=0 {v|=high;}
        v
    }).collect();
    g.sort_unstable();
    g.dedup();
    g
}

fn solve(steps:usize)->bool {
    let mut root:Family=(0..512u16).filter(|m|m.count_ones()==5).collect();
    root.retain(|&m|m!=31 && m!=481);
    assert_eq!(root.len(),124);
    println!("budget={} inputs={} rank={}",steps,root.len(),rank(&root));
    let mut states=HashSet::from([root]);
    for d in 1..=steps {
        let mut next=HashSet::new();
        let mut pruned=0u64;
        for f in &states {
            for i in 0..9 {
                for j in 0..9 {
                    if i==j {continue;}
                    let mut g=after(f,1<<i,1<<j);
                    if rank(&g)>steps-d {pruned+=1; continue;}
                    relabel(&mut g);
                    next.insert(g);
                }
            }
        }
        println!("gates={d:2} tried={:10} rank_pruned={pruned:10} unique={:9}",
                 states.len()*72,next.len());
        if next.is_empty(){return false;}
        states=next;
    }
    assert!(states.iter().all(|f|f.len()==1));
    true
}
fn main(){
    for arg in std::env::args().skip(1){
        let n=arg.parse::<usize>().unwrap();
        println!("solution={}",solve(n));
    }
}
