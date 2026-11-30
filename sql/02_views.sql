create or replace view vw_riepilogo_reparti as (
select dip.nome_reparto,
       dip.sede,
       count(d.id_dipendente) as numero_dipendenti,
       round(avg(d.stipendio)::numeric, 2)::float as stipendio_medio,
       round(avg(extract(year from age(current_date, d.data_assunzione)))::numeric, 1)::float as anzianita_media,
       sum(d.stipendio) as spesa_stipendi,
       dip.budget
from dipartimento dip
inner join dipendente d on d.id_dipartimento = dip.id_dipartimento
group by dip.nome_reparto, dip.sede, dip.budget
);

create or replace view vw_assunzioni_per_anno as (
select extract(year from data_assunzione)::int as anno,
       count(*) as numero_assunzioni
from dipendente
where data_assunzione is not null
group by extract(year from data_assunzione)
order by anno
);

create or replace view vw_fasce_stipendio as (
select dip.nome_reparto,
       case
           when d.stipendio < 2000 then 'Bassa'
           when d.stipendio < 3000 then 'Media'
           else 'Alta'
       end as fascia,
       count(*) as numero_dipendenti
from dipendente d
inner join dipartimento dip on d.id_dipartimento = dip.id_dipartimento
group by dip.nome_reparto, fascia
);
